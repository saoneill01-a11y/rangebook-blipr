#!/usr/bin/env python3
"""Look through a BLIPR long recording (Teensy 0.2.14 `long` command, /shots/longNNN.bin) for bullets.

    python tools/long_view.py long001.bin                  list the strongest bullet-like events
    python tools/long_view.py long001.bin --vmin 2000 --vmax 3400
    python tools/long_view.py long001.bin --cut 7.512      write s-format file(s) around 7.512 s for firmware/test/replay
    python tools/long_view.py long001.bin --plot 7.512     save a spectrogram picture around 7.512 s (needs matplotlib)

Events are found the way a person would on a spectrogram: short frames (256 samples, hop 64), each frequency compared
with its own usual level over the whole file (so steady interference lines don't count), and only frequencies inside
the velocity window (approaching or receding side). Frames standing out by --db or more that sit close in time are
grouped into one event; events are ranked by how strong and how long they are.
"""
import argparse, json, os, sys
import numpy as np

C = 299792458.0


def load(path):
    b = open(path, "rb").read()
    h = json.loads(b[:512].decode("ascii", "replace").strip())
    if h.get("fmt") != "blipr-long1":
        sys.exit(f"{path}: not a BLIPR long recording")
    blk, ch = int(h["blk"]), int(h["chunk"])
    x = np.frombuffer(b[512:], dtype="<u2")
    nchunk = len(x) // (2 * ch * blk)
    x = x[: nchunk * 2 * ch * blk].reshape(nchunk, 2, ch * blk)
    I = x[:, 0, :].reshape(-1).astype(np.float32)
    Q = x[:, 1, :].reshape(-1).astype(np.float32)
    return h, I, Q


def spectrogram(z, L=256, hop=64):
    n = (len(z) - L) // hop
    w = np.hanning(L).astype(np.float32)
    idx = np.arange(L)[None, :] + hop * np.arange(n)[:, None]
    out = np.empty((n, L), np.float32)
    step = 20000
    for a in range(0, n, step):
        seg = z[idx[a:a + step]] * w
        out[a:a + step] = np.abs(np.fft.fft(seg, axis=1)) ** 2
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--vmin", type=float, help="fps (default: the file's window)")
    ap.add_argument("--vmax", type=float)
    ap.add_argument("--db", type=float, default=11.0, help="frame threshold over each frequency's usual level (dB)")
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--cut", type=float, action="append", default=[], help="time (s): write an s-format file around it")
    ap.add_argument("--plot", type=float, action="append", default=[], help="time (s): save a spectrogram picture")
    a = ap.parse_args()

    h, I, Q = load(a.file)
    fs = float(h["fs"])
    print(f"{a.file}: {len(I) / fs:.2f} s at {fs:.0f} Hz, fw {h.get('fw')}, lost blocks {h.get('lost')}, "
          f"overruns {h.get('ovr')}, worst SD delay {h.get('maxlag_ms')} ms")
    zero = (I == 0) & (Q == 0)
    z = (I - np.median(I[~zero])) + 1j * (Q - np.median(Q[~zero]))
    z[zero] = 0
    z = z.astype(np.complex64)

    L, hop = 256, 64
    S = spectrogram(z, L, hop)
    f = np.fft.fftfreq(L, 1 / fs)
    hw = C / (2 * float(h["f0"]))                      # metres per second per Hz of Doppler
    vmin = (a.vmin if a.vmin else float(h["vmin"])) * 0.3048
    vmax = (a.vmax if a.vmax else float(h["vmax"])) * 0.3048
    # the bullet's line can sit lower than its speed while it's seen at an angle: allow down to 80 % of vmin
    band = (np.abs(f) * hw >= 0.8 * vmin) & (np.abs(f) * hw <= vmax * 1.05)
    usual = np.median(S, axis=0) + 1e-9
    R = 10 * np.log10(S[:, band] / usual[band])
    fb = f[band]
    best = R.max(axis=1)
    kbest = R.argmax(axis=1)
    t = (np.arange(len(best)) * hop + L / 2) / fs

    hits = np.where(best >= a.db)[0]
    events = []
    gap = int(0.001 * fs / hop)                         # frames closer than 1 ms belong to the same event
    for k in hits:
        if events and k - events[-1][-1] <= gap:
            events[-1].append(k)
        else:
            events.append([k])
    rows = []
    for ev in events:
        ev = np.array(ev)
        db = best[ev]
        fr = fb[kbest[ev]]
        side = "away" if np.median(fr) < 0 else "toward"
        # a bullet's line moves smoothly: the longest run of frames each within 2 frames and 60 fps of the last
        v = fr * hw / 0.3048
        run = best_run = 1
        for j in range(1, len(ev)):
            run = run + 1 if (ev[j] - ev[j - 1] <= 2 and abs(v[j] - v[j - 1]) <= 60) else 1
            best_run = max(best_run, run)
        sc = best_run * 100 + float(np.sum(db - a.db + 1))
        rows.append((sc, t[ev[0]], t[ev[-1]], len(ev), db.max(), np.abs(fr[0]) * hw / 0.3048, np.abs(fr[-1]) * hw / 0.3048, side, best_run))
    rows.sort(reverse=True)
    print(f"{len(rows)} events with frames >= {a.db:.1f} dB in {vmin / 0.3048 * 0.8:.0f}-{vmax / 0.3048 * 1.05:.0f} fps")
    print(f"{'start s':>9} {'end s':>9} {'frames':>6} {'smooth':>6} {'best dB':>7} {'fps first':>9} {'fps last':>9} side")
    for r in rows[: a.top]:
        print(f"{r[1]:9.4f} {r[2]:9.4f} {r[3]:6d} {r[8]:6d} {r[4]:7.1f} {r[5]:9.0f} {r[6]:9.0f} {r[7]}")
    if rows:
        print("Ranked by 'smooth' (the longest run of frames on one smoothly moving line), then strength. A real bullet: a")
        print("smooth run of 8+ frames over ~1-10 ms whose speed climbs a little then levels off (fps last near the")
        print("chronograph's). Scattered single frames are noise. --cut <start s> writes it out for firmware/test/replay.")

    base = os.path.splitext(a.file)[0]
    for tc in a.cut:
        pre, n = 12 * 1024, 78 * 1024                   # the same shape as a triggered capture
        i0 = max(0, int(tc * fs) - pre)
        seg_i = I[i0:i0 + n].astype("<u2")
        seg_q = Q[i0:i0 + n].astype("<u2")
        n = len(seg_i)
        hdr = {"fmt": "rchrono1", "fw": h.get("fw"), "shot": 0, "fs": fs, "n": n, "t0": (int(tc * fs) - i0) / fs,
               "pre": int(tc * fs) - i0, "f0": h["f0"], "cal": h["cal"], "lat": h["lat"], "behind": h["behind"],
               "vmin": vmin, "vmax": vmax, "snr": h["snr"], "code": -1, "v0": 0,   # m/s, as in triggered captures
               "from": os.path.basename(a.file), "at": tc}
        txt = json.dumps(hdr, separators=(",", ":")).encode()
        out = f"{base}_cut{tc:.3f}.bin"
        with open(out, "wb") as fo:
            fo.write(txt.ljust(510) + b"\r\n")
            fo.write(seg_i.tobytes())
            fo.write(seg_q.tobytes())
        print(f"wrote {out} ({n} samples, the time you gave at {hdr['t0'] * 1000:.1f} ms)")

    for tp in a.plot:
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
        except ImportError:
            sys.exit("--plot needs matplotlib")
        k0 = max(0, int((tp - 0.01) * fs / hop))
        k1 = min(len(S), int((tp + 0.03) * fs / hop))
        img = 10 * np.log10(np.fft.fftshift(S[k0:k1] / usual, axes=1).T)
        ff = np.fft.fftshift(f)
        sp = ff * hw / 0.3048
        plt.figure(figsize=(10, 5))
        plt.imshow(img, aspect="auto", origin="lower", vmin=0, vmax=25, cmap="magma",
                   extent=[t[k0] * 1000, t[k1 - 1] * 1000, sp[0], sp[-1]])
        plt.colorbar(label="dB over the usual level")
        plt.xlabel("time (ms)")
        plt.ylabel("speed (fps, negative = going away)")
        plt.title(f"{os.path.basename(a.file)} around {tp:.3f} s")
        out = f"{base}_{tp:.3f}.png"
        plt.savefig(out, dpi=110, bbox_inches="tight")
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
