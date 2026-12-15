# Range Book BLIPR: notes for Claude Code

BLIPR (Ballistic Launch Inspection Portable Radar) is Sean's DIY 24 GHz radar chronograph for Range Book.
Sean is a target shooter, not a programmer: explain things in plain words, keep answers short, and ask
before anything that costs money or can't be undone. The repo is saoneill01-a11y/rangebook-blipr, public since Nov 27, 2026 (anything pushed is visible to everyone);


## What's where

| Folder | What |
|---|---|
| `firmware/BliprTeensy/` | Teensy 4.1: samples the radar (I/Q, 600 kS/s), finds shots, measures velocity (`radar_dsp.cpp`), saves raw recordings to SD |
| `firmware/BliprBLE/` | ESP32-C3 SuperMini: Bluetooth to Range Book, OLED, battery gauge, sensor kit (SHT45 + DFRobot 10-DoF), OTA updates |
| `firmware/test/` | `sim_test.cpp` (simulated shots), `replay.cpp` (runs real recordings through `radar_dsp.cpp`) |
| `firmware/PROTOCOL.md` | Bluetooth and serial interface; `firmware/README.md` has the commands and the change history |
| `tools/` | `blipr_log.py` (session logger), `pull_shots.py` (copy recordings off the SD), `make_test_recordings.py` |
| `case/` | 3D-printed case: `blipr_case.py` builds every part (`out/`); the base starts from Sean's CAD in `user_edits/` |
| `pcb/` | Circuit board v1.2 (filters on the board; Nov 26, not ordered yet). v1.1 (Sean has 4 spare boards) is frozen in `pcb/v1.1/`: don't change either board's copper without asking |
| `pictures/` | Wiring pictures (`pics.py`) |
| `docs/` | This setup guide, ideas for later |

The Range Book web app (saoneill01-a11y/rangebook, `dev` and `main`) is a separate repo. It ships the
ESP32 firmware file in `public/blipr/` for Bluetooth updates; changing that is not part of this repo
(see "Range Book" below for its rules).

## Working with Sean

- Plain words, short answers. He asks good practical questions; answer the question, then stop.
- **Show a mockup before any physical change** (case, PCB, wiring): a picture he can check first, then build
  after he says yes. 2D views of the case are drawn from above with the front edge at the top (he caught a
  mirrored mockup once; both axes are flipped to match how he holds it).
- Ask before anything that costs money (orders, PCBWay) or can't be undone (force-push, deleting files,
  wiping the SD card or settings).
- Never change the PCB copper without asking; v1.1 is already made (Sean has 4 spares and still needs its instructions).

## Range Book (only if Sean asks for app work)

- BLIPR is released (Nov 27, 2026): its app code is on `dev` and `main` (2.53.x). App work goes on `dev`; release
  dev to `main` only when Sean says so (README-only fixes may be cherry-picked to main too; they don't trigger a build).
- The `chrono` branch is fully merged. Sean keeps it but doesn't want it updated: don't push to it or merge into it.
  Its image (`rangebook:chrono`) no longer gets updates; the release image is `rangebook:latest` (built on push to main).
- Test the server only against a copy of the data folder (`DATA_DIR=<copy>`), never his real data.
- An ESP32 firmware release for Bluetooth updates: copy the built `BliprBLE-<ver>.bin` into
  `public/blipr/` and update the `esp` entry in `public/blipr/firmware.json` (version, file, size in bytes, md5; the app image `BliprBLE.ino.bin`, not the merged file). The app
  checks the md5, and the ESP32 rolls back if the new firmware doesn't confirm within 15 s.
  Currently shipped: 0.2.20 (780544 bytes, md5 aac87886042cb86a6981281b70e53d8a; in main since 2.53.0). A new one goes on
  `dev`, then a release to `main` (Sean's say-so). Sean's own Unraid server doesn't run the published image:
  it builds from its `rangebook-src` folder (copy `main`'s files there, then run that folder's `update.sh`; data is separate; back up first).
- On `dev`, not released (Dec 15): 2.55.79. BLIPR range picker on connect (not on reconnects), the range on the BLIPR button, Live target's top bar
  and the pill, and a suggestion to switch when a shot is within 100 fps of an edge or a ladder's next charge could pass it (`advice()` in
  RB_BTCHRONO). Ranges: 150-800, 600-1500, 1200-2400, 2000-3400, 2800-4200. Tested with a pretend BLIPR only. When it's released, update the
  build guide's "four buttons" line (firmware tab, `docs/build_guide/4_firmware.md`).
- Released Dec 15, 2026: Range Book 2.55.77 (main = dev; demo, hosted and Sean's server all updated). SNAPR is in it but hidden.
  Feedback and ideas is the first box on Account, linking to the rangebook Discussions post; the BLIPR guide links to this repo's
  "Built one?" post. Plan: leave this version out 2-3 weeks so its download count shows the number of active installs.
- Released Dec 6, 2026: Range Book 2.55.71 (main = dev, demo and hosted updated, Sean's Unraid server updated from the zip).
  With two chronographs: the shot popup has one row each ("no data" for a miss) and the difference, 7 s on screen. Live target:
  At the bench folds to one line, Velocities under it (Avg/SD/ES, scrolling list, both chronographs); saved targets keep both
  velocities; Keep shooting reopens a saved target. iPhone app build 5 (Save Image for target photos, `ios` branch a8143ea)
  still has to be built and uploaded (handed to the BLIPR standalone iPhone app chat).

## Where things stand (Nov 11, 2026)

- **Bench tests, Nov 8:** Teensy flashed with 0.2.2 (0 overruns, SD ok on a 32 GB A1 card; an 8 GB card wasn't
  read). Fake-bullet test passed: 2800/1100/3300 fps read 2800.1/1100.0/3299.9. Saving a shot took 2.2-3.6 s:
  check later whether a shot during a save is missed. ESP32 flashed with 0.2.3; Bluefy connects to RB BLIPR.
  Teensy-ESP32 link test passed (fake shots reach the ESP32 and Bluefy). Radar not tested yet. VIN-VUSB trace
  cut and checked Nov 9: from now on the Teensy runs (and can be programmed) only with BLIPR switched on.
  Battery gauge checked Nov 9 (no modules in): cell 3.58 V, ESP32 GPIO3 hole 1.70 V (ratio 2.106, as designed);
  use this pair if the gauge needs calibrating.
- **First power-up with the radar, Nov 10:** works (DC mid-scale, no clipping), but a steady tone at 105.8 kHz
  (reads 2149 fps, 22-35 dB SNR) came from the battery holder's boost converter (real frequency ~494 kHz, aliased).
  It stays with the radar unplugged or covered and with the ESP32 out; a USB power bank instead gave its own tones
  (126/252 kHz). Likely path: the Teensy's unfiltered 5 V (its ADC reference). Fix ordered (arrives Wed Nov 11):
  22 uH inductor in the holder's red wire + 470 uF and 1 uF across J1 (`pictures/out/power_filter.png`); retest with
  `live` and `rec`. Backups: fs=500000 moves the holder tone to ~110 fps; the planned pre-trigger tone rejection.
  The ESP32 also adds broadband noise (rms ~20 -> 8 counts with it out): look at that next. Right now the holder is
  off J1 and a power bank is wired there instead. ESP32 0.2.4 (screen flipped 180) is flashed.
- **Nov 11, filter fitted** (22 uH in the holder's red wire, 470 uF + 1 uF on J1): the tone is gone with the radar
  unplugged, but with the radar on it still reaches 12-13 dB, picked up through the air from the holder's converter
  itself (gone with the holder held away; moving its wires or a grounded foil wall did nothing). **The Teensy is now
  set to `fs=500000`** (saved setting; `defaults` puts it back to 600000): the holder tone lands at ~99 fps, below
  vmin, and `rec` says "no signal". `sim_test 500000` reads every case as well as 600k (22LR +1.9 fps; weak echo
  4/5 vs 2/5; 0/20 false shots). Noise floor with the radar on and the ESP32 out: rms ~7.5 counts. Next: ESP32 back in.
- **Nov 11 evening, ESP32 back in** (recordings in `recordings/2026-11-11_bench_noise/`, `tools/tones.py` lists the lines):
  ESP32 0.2.5 runs I2C at 250 kHz (the 400/100 kHz bus showed as 2035 fps). A real 94.3 kHz line (1921 fps, 10-13 dB;
  same frequency at fs 400/500/600k) comes from the ESP32 itself (stays with display and sensors unplugged, weaker
  without the sensor cable). **First live fire (.22LR subsonic, ~1067 fps on Sean's Rangecraft)**, session
  `sessions/2026-11-11_1934`: BLIPR armed false-triggered ~2x a second with no shots (432 triggers; not the SD saves,
  not the Rangecraft): the trigger is broadband and fires on the ESP32's I2C bursts (screen redraw every 500 ms).
  Triggered captures read a steady ~1134 fps line (likely 2x the I2C byte rate) and, with the Rangecraft on, ~1695 fps
  (gone with it off: two 24 GHz radars side by side beat). Sean's real shot wasn't identified yet (fired ~19:35; the
  SD card has the captures). Teensy left disarmed with save=0, fs=500000. Plan: ESP32 quiet while armed (no screen
  redraws or sensor reads until a shot result arrives), Teensy trigger on in-band energy only, then the planned
  pre-trigger line rejection; bench-test armed with no shots (should stay silent) before live fire again.
- **Later Nov 11:** ESP32 0.2.6 (quiet mode) flashed: the ~1134 fps false readings are gone, but armed with no shots
  BLIPR still triggers ~2x a second on Bluetooth bursts (no phone: advertising; phone connected: also a steady
  115 kHz line, 2344 fps at 16 dB). Bursts (s00522-s00999): ~18 dB broadband, +26 dB below 15 kHz, but in-band
  bins reach 25-31 dB at 15-21 kHz; they last 1-2 blocks (2-4 ms). Range Book on connect pushes its own settings
  (window 300-4500, arm 0). The .22 shot (19:35) isn't in any capture (no 46-54.5 kHz track): likely missed while
  BLIPR was busy with a false trigger. The Teensy saves only up to s00999 (later captures weren't saved: check).
  Next: Teensy quick-reject (a trigger must show a sustained in-band line for several ms before a full capture,
  so bursts cost milliseconds, not ~0.6 s), Bluetooth slower while armed (longer connection interval), then the
  pre-trigger line rejection in `radar_dsp.cpp`.
- **Nov 11, 20:30: Teensy 0.2.3 + ESP32 0.2.7 flashed** (quick check after each trigger; slow Bluetooth while quiet).
  Bench, armed, ESP32 in its socket, no shots: no phone 0 shots / 29 dropped triggers in ~70 s; phone connected 0 shots /
  0 dropped in ~75 s. The analysis can still lock onto steady lines (94 kHz = 1921 fps, 115 kHz = 2344 fps with the
  phone) if a real shot passes the quick check: keep the window clear of them (.22: 600-1800) until the pre-trigger line
  rejection is in `analyze()`. Next: live fire to see the real echo.
- **Nov 11, 20:37-20:46, live fire outside (.22LR subsonic, ~1067 fps on the Rangecraft).** Phone connected: ~35
  dropped triggers a second (the phone link stayed fast outside, though inside it went quiet); phone disconnected: ~1 a
  second. Range Book resets the window to 300-4500 and can disarm on connect, and connecting/disconnecting the phone
  makes a short ~2333 fps line that passes the quick check (3 false shots). **The string fired 20:43-20:45 (phone off,
  quick check on) recorded no shots**: dropped triggers stayed at the background rate, so the .22 shots either didn't
  trigger or the quick check dropped them (dropped triggers aren't saved). Sean fired 4 shots about 5 s apart. Teensy 0.2.4
  (flashed) adds `set qc=0` (quick check off, RAM only, back to 11 dB after a restart) and prints each shot's quick-check
  line. With qc=0 and the ESP32 in, Bluetooth triggers (~1/s) keep BLIPR busy, so: **next session, start here:**
  0. Done Nov 25 (new Mac; needed Rosetta for arduino-cli's ctags): **Teensy 0.2.6 + ESP32 0.2.9 flashed**. Bench,
     armed, no shots: no phone 0 triggers / 2 min; phone connected 0 shots, 1 dropped trigger / 5 min (Range Book left
     the window alone). The in-band check takes ~640 of 2048 us per block. Teensy left armed, 600-1800, save=1.
     ESP32 USB prints didn't show on the Mac (connect lines expected): check later. New Mac ports: Teensy
     `/dev/cu.usbmodem208996901` / upload `usb:1130000` or `usb:1140000` (depends on the Mac port; `arduino-cli board list`), ESP32 `/dev/cu.usbmodem101`.
  1b done Nov 25 (`sessions/2026-11-25_jumper_test/`), phone connected, counted with the OLD trigger (`band=0`, then
     put back to 15): ESP32 in socket + its USB to the Mac ~1/s; in socket, USB out ~31/s; on 30 cm jumpers ~31/s;
     jumpers with BLIPR's 5 V wire off and a power bank in the ESP32's USB-C 0 in 2 min. **The bursts are conducted
     through BLIPR's 5 V to the ESP32, not radiated.** Fix: an LC filter on the ESP32's 5 V (like the holder's: 22 uH +
     470 uF + 1 uF), mockup first. With the new trigger (`band=15`) the bursts already cause 0 triggers (1 min, USB out).
     **Filter built Nov 25** (`pictures/out/esp_filter.png`): ESP32's 5V header pin cut, L2 22 uH from the socket's
     5V hole (or D1's leg) to the pin stub, C29 470 uF + C30 1 uF across the module's 5V and GND. Board copper
     untouched. Result, ESP32 back in its socket, no USB, phone connected, old trigger: **0 bursts in 2 min** (was ~31/s);
     noise rms 7.7 counts, same as with the ESP32 out. The phone's steady 114 kHz (2322 fps) line is still there
     (outside 600-1800; analyze() rejects pre-trigger lines). `band=15` restored.
     **114 kHz tone hunt, Nov 25** (`live 114014`, Teensy 0.2.7): ~15-17 dB, same frequency at fs 600k (real, not
     aliased); not the phone (unchanged with distance and with Bluefy disconnected); gone while the ESP32's RST is held,
     so the ESP32 makes it. Likely its loop() spinning ~100k times a second; ESP32 0.2.10 rests 2 ms per pass while
     quiet. **The ESP32's USB stopped working after the filter build** (board bent slightly when the 5V pin was cut; not
     seen by the Mac even in BOOT mode). The Bluetooth update failed (dropped at 0-15%, even in the fast setup minute);
     then USB worked again and **0.2.10 was flashed over USB**: the module may have an intermittent joint after the bend
     (spare SuperMini worth having). Also shipped 0.2.10 on chrono (76efdeb) for Bluetooth updates.
     **Bluetooth updates fixed (ESP32 0.2.12):** they died at 0-15% ("update stopped (not started)") because loop()'s
     20 s stall check read the clock before the last-piece time, so a piece arriving in between wrapped the difference
     and cancelled the update. Fixed; 0.2.12 (USB) -> 0.2.13 (Bluetooth) worked, ~30 s. The ESP32's USB is seen by the
     Mac only with the module OUT of BLIPR (in the socket it isn't, even in BOOT mode): flash it out of BLIPR, or by
     Bluetooth. **114 kHz tone gone with 0.2.13** (ESP32 back in BLIPR, USB out, quiet): 3 dB at 114 kHz (was 15-17),
     no steady line above 10 kHz (strongest ~8 dB, random). Cause confirmed: loop() spinning flat out.
     **Lit screen test (ESP32 0.2.15, "Show each shot for", Nov 25):** screen lit and static (no redraws): radar noise
     rms 12.2 counts and a tone at ~11.7 kHz (~240 fps); dark: rms 7.8, no tone. The OLED's own charge pump costs ~4 dB
     of sensitivity while lit. Default stays 3 s.
     **ESP32 0.2.16 on BLIPR (Bluetooth update), checked Nov 25:** level, weather 10 s, READY 2 s, dark, Teensy armed by
     itself. Shots show string stats, no weather. "Show each shot for" (default 3 s) in Range Book's settings.
     **ESP32 0.2.19 (after-shot re-level check) works on BLIPR, Nov 25:** tilted, a test shot brought the level back;
     re-levelled, READY, dark. Limits 1 degree tilt / 5 degrees turn (RELEVEL_DEG, RETURN_DEG): check at the range
     that recoil or the rifle's steel doesn't set off needless re-levels.
     ESP32 0.2.20 (shipped, not installed yet): "Disable the level" button in Range Book (LEVELCHK 0/1, saved, config
     "lvl") for shooting at an angle: off = no level at power-up, no re-level after shots, heading follows silently.
     **Nov 26, first real .22 echoes** (CCI SV, 5 shots, `recordings-kept/2026-11-26_22lr_cci_sv/`): all triggered,
     echo 15-24 dB but only ~6-8 ms; all read "weak" on 0.2.7. **Teensy 0.2.8** (flashed Nov 26) reads 4 of 5:
     992-1042 fps vs Sean's Athlon 980-1041 (avg 1017). Quick check now off by default. Next: a longer .22 string with
     the Athlon's numbers next to BLIPR's (Rangecraft off while BLIPR records, or far apart), then a rifle.
     **Nov 26, 10:41-10:43, first live .22 string on Teensy 0.2.8** (`sessions/2026-11-26_1040`): 5 of 5 read, no false
     shots: 1025.0, 1034.3, 1030.4, 1024.2, 1058.5 (avg 1034.5, SD 14.0, ES 34; tracked 0.8-2.2 m, 7-10 points, 14-18 dB).
     Second string 10:50-10:51: 4 of 5 read (1051.4, 996.5, 996.1, 1045.6; shot 6 "weak", 5 points: look at its
     recording). All 10: 9 read, avg 1029.1, SD 22.0, ES 62.
     Shot 6 (s01051) and s01041: the echo starts 1.5-2 ms before the trigger and its angle climb (276 -> 316 m/s) isn't in
     the track, so the muzzle time is the (late) trigger and most points are dropped. Tried (Nov 26, not kept): taking
     the climbing frames before the track for the muzzle time. Read all 15 .22s (avg 1022, nearer the Athlon's 1017)
     but moved simulated rifles 3-20 fps low, even with the frame-window model. Needs a better muzzle-time method.
     Recordings: `recordings/2026-11-26_22lr_b/` (s01046-s01055).
     Athlon (Nov 21, same gun/ammo, 29 shots): avg 1017, SD 15.2, 980-1041. BLIPR reads ~17 fps (1.7 %) higher on
     average: day/temperature or calibration (f0, lat/behind). Next: shoot BLIPR and the Athlon on the same shots (apart,
     or one at a time) to set `cal`.
     Nov 26: after a night on the charger the holder's button didn't switch BLIPR on until the cell was pulled and put
     back (the holder's charge/protection logic?): watch for it.
     Lid v0.12 (screen window 1 mm taller) to print.
     **Next session:** live fire, .22 CCI Standard Velocity, window 950-1200, `set qc=0`, save=1 (step 2 below).
     After it: measure `live 114014` with the ESP32's USB unplugged.
     **Nov 27, first BLIPR + Athlon on the same shots** (`sessions/2026-11-27_1439`, `recordings-kept/2026-11-27_38spl_athlon/`):
     .38 Special 158 gr handloads (progressive press, uneven charges) from a lever-action rifle, BLIPR beside the muzzle,
     Teensy 0.2.8. The Athlon on causes no extra noise, tone or triggers (1 min each, armed, no shots). Shot 1 (733 fps)
     was below the 800-1200 window and never triggered (the in-band trigger only hears the window): set vmin well below
     the expected speed. Window 600-1200 after that: 9 of 10 read, **-3.1 fps avg vs the Athlon (SD 4.0, -8.9 to +3.3)**,
     so `cal` stays 0 for now (the .22's +17 was against a different day). 1 shot "noisy" (accel +252, s01063).
     2 false reads ~1135 fps ~0.8 s after a shot (s01062, s01066: +55.7 kHz line, the old ESP32 I2C line): the ESP32
     drawing the shot result while the Teensy is re-armed. **Teensy 0.2.9 flashed Nov 27:** no trigger for 1.5 s after a
     capture (was 0.25 s; `set hold=<ms>`, not saved). Not live-fire tested yet: check the false reads are gone.
     Sean measured the setup: radar 6" (0.152 m) beside the bore, 3" (0.076 m) behind the muzzle; saved as lat/behind.
     Replaying the 10 .38 shots with it: 9 of 10, -0.6 fps vs the Athlon (was -3.1 with 0.102/0.102). Ask for these
     two numbers whenever BLIPR is moved.
     **String 2, 15:14-15:20, Teensy 0.2.9 with lat 0.152 / behind 0.076** (`sessions/2026-11-27_1512`, kept with string 1):
     10 of 10 read, **no false reads** (the 1.5 s hold-off works), +3.4 fps vs the Athlon (SD of the difference 4.2),
     774-1057 fps. Replaying both strings (20 shots): lat 0.102 -3.5 fps (19/20), lat 0.13-0.14 / behind 0.076 -0.2 to
     +0.2 (20/20), lat 0.152 +1.5 (19/20). The two strings differ by ~4-7 fps at the same setting, so this is about as close
     as the data can pin it; `cal` stays 0. Sean chose 5" (lat 0.13, behind 0.076) and will set it himself at the range;
     BLIPR still has 0.152 saved. **Next:** supersonic ammo at the range (can't be shot at home). Set the window
     well below the expected speed (the in-band trigger only hears the window) and check lat/behind for that setup.
     **Nov 29, first 5.56 (~3000 fps, Athlon 3003/3033/3012/3004), BLIPR 6" beside, 6" behind the muzzle: 0 shots read.**
     First ~10 rounds missed because the Teensy sat in USB drive mode (plugged into the Mac, no logger to send `arm`)
     and the SD card was out. Then, armed: the in-band trigger (15 dB), the old broadband trigger (`band=0`, 9 dB) and
     `band=10` never fired on a shot; two band=10 captures (`recordings-kept/2026-11-29_556_none/`) show no bullet track
     near -145 kHz. A 5.56 crosses 0.8-2.2 m in ~1.5 ms (a .22 took ~5 ms), so the echo is in fewer/shorter frames, and the
     AR's muzzle device blows gas toward BLIPR. Open: is the echo below ~10 dB (needs a matched/coherent detector or a
     longer look), or is BLIPR's position wrong for a rifle (try 12-18" behind the muzzle, further aside)? Also a
     ~30 ms broadband "click" (positive frequencies, 12-17 dB) is in every shot capture since Nov 26 but not an idle `rec`
     (ESP32/Bluetooth after a shot? not yet traced). **BLIPR was left with `band=10` saved: put `set band=15` back.**
     **Nov 29, .308 at ~2766 fps** (Athlon on the same shots), BLIPR 6" beside, 12" behind the muzzle, `band=10`
     (`recordings-kept/2026-11-29_308_athlon/`): BLIPR triggered on 6 of 7 of Sean's shots but read none ("weak", 1-3
     points). The recordings show why: a clear ~20 dB echo lasting only 1.5-2 ms, starting ~2 ms BEFORE the trigger,
     its Doppler climbing (angle) from ~2450 to ~2750 fps; the last frames sit within ~10-30 fps of the Athlon. So the
     radar sees a .308 fine; `analyze()` misses it because it tracks from the (late) trigger with frames too long for a
     1.5 ms echo, and the angle climb needs the lat/behind model. Next (radar_dsp.cpp, full test procedure, Sean's OK):
     search the pre-trigger frames, short frames (~0.25-0.5 ms) for fast bullets, fit the climb with the geometry.
     A neighbour's .270 ~8 ft away also triggers BLIPR (s01087/88). One USB drop at 13:45 (BLIPR kept running).
     **Teensy 0.2.10 flashed Nov 29** (fast-bullet mode for windows from 1,500 fps: 0.5 ms frames, look 10 ms before the
     trigger, in-band trigger at most 10 dB; `sessions/2026-11-29_fast_mode/`). `band=15` saved again. Replay: 2 of 4 clear
     .308s read (9-13 fps under the Athlon); not live-tested yet. SD card cleared of old 3D-printer files (29 GB free);
     every recording is also in `recordings/sd_all/`.
     **Nov 29 evening, false "no read"s at home** (`sessions/2026-11-29_1949`, `_2004`): in a rifle window BLIPR triggered
     4-6 times a minute on the ESP32's Bluetooth bursts (unconnected advertising, or Range Book busy with the settings
     open); connected and left alone, 0 in 3.5 min. **Teensy 0.2.11 flashed:** a no-signal trigger is never shown or
     sent; in a fast window it isn't counted or saved and BLIPR re-arms at once (~0.2 s). Range Book 2.55.42 (dev) also
     pauses BLIPR while its settings are open. If bursts still bother it: Sean is fine with BLIPR not listening at all
     while no Bluetooth client is connected (he doesn't expect stand-alone use).
     Same evening the Bluetooth link dropped twice (once came back by itself; once only after switching BLIPR off/on AND
     refreshing Range Book). Teensy side stayed fine. Watch for it: the ESP32 module was bent on Nov 25 (intermittent
     joint suspected; spare SuperMini on hand). Range Book 2.55.44: tapping a reconnecting tile forgets the stale link
     and opens the pairing list (no refresh needed). Next: a live rifle string (window from ~2000), then Range Book's
     window preset buttons, named by SPEED, not gun type (Sean shoots .38 Special from a .357 rifle at ~1,000 fps):
     Slow 600-1,500, Medium 1,200-2,400, Fast 2,000-3,400, Very fast 2,800-4,200 fps, beside the existing 'from the load'
     (75-125%) button. Fast mode follows vmin >= 1,500 fps, never the gun type.
     Released to main as Range Book 2.55.45 on Nov 29 (Sean said so; dev = main then). Done Nov 29: 2.55.33 the four speed buttons,
     2.55.34 Connect BLIPR beside Connect Athlon on range trips, 2.55.35 thinner trip bar and tapping the connected
     chronograph opens its settings. Sean checked 2.55.35 with BLIPR connected: settings open, buttons there. 2.55.38: the sheet says
     Velocity range (FPS) = four buttons showing just the numbers, no names or examples (Sean: no typed boxes, fewer words), no second-chrono button there (zip in Downloads, not yet checked).
     **Dec 6, live fire with the Athlon on every shot** (sessions `2026-12-06_1225` to `_1444`; kept: `recordings-kept/2026-12-06_308_athlon/`,
     `_556_none/`). **.308 (~2770 fps):** BLIPR 4" below the bore missed about half (no echo at all: the beam is narrow up/down);
     level with the bore reads nearly all. Teensy 0.2.12 (`set keepns=1`, RAM only: keep a fast window's no-signal captures)
     and **0.2.13 flashed** (fast-mode noisy limit 3.5 m/s; live .308s at 2.51-2.73 were good). Best .308 setup: case level with
     the bore, 7.5" beside, 12" back, **angled ~6 degrees in** (beam centre crosses the bullet path ~5 ft downrange): 5 of 5, +6.5 fps
     vs the Athlon, SD of the difference 0.9 (parallel: spread +3 to +14). **5.56 (~2990 fps): 0 of 4 again**, and the captures
     show no echo at all (.308 from the same spot: ~25 dB). Suspect the amplifier's response at ~147 kHz (.308 is ~136 kHz):
     bench-test it before more 5.56. **300 BLK subsonic (~950-1030 fps): 10 of 10**, strong echo (16-22 dB, 14-23 points, ~10 ms);
     with lat = the measured radar-centre-to-bore line (6.6" over, 1.5" low = 6.8", `lat=0.172`, behind 0.254): -2.6 fps avg, SD ~4.
     **Measure lat from the radar's centre** (it sits ~1.5" below the case's top edge), not the case. The rifle strings fit best with lat
     ~1-2" under the case measurement, so re-check them with the radar-centre rule. Empty triggers every ~10-30 s at the range in a fast
     window (harmless, thrown away). 300 BLK kept in `recordings-kept/2026-12-06_300blk_athlon/` (replay: lat 0.18 = -0.2 fps, SD 4.2). `firmware/prebuilt/` not updated for 0.2.13 yet.
     **Teensy 0.2.14 flashed Dec 6 evening:** `long [s]` records without a trigger straight to `/shots/longNNN.bin` (file space
     reserved first; bench 10 s and 20 s: 0 lost, 0 overruns, worst SD delay 18 ms, no jumps at the joins, noise rms 7.7).
     `tools/long_view.py` ranks events by how long a smooth line runs (a .308 echo: 17 frames; noise: 4 or fewer).
     **Next 5.56 session:** Sean says ready, send `long 20` (commands.txt), he fires once within 20 s, read the 'Fire now' line
     back to him first. Then long_view the file for the echo's real strength. Sean's shooting is mostly suppressed (little
     muzzle blast to trigger on). A removable horn on the front (flares side to side, ~40 mm wide, ~35-40 mm long, foil on the
     inside) was discussed for ~+10 dB: mockup first; test it on .308 echo strength with and without. **Printable: `case/horn.py` -> `case/out/horn.stl`** (Dec 6).
     **Planned Dec 7: .22 LR horn test at home** (Sean's idea): BLIPR in one spot (angled in, measure lat/behind from the radar
     centre), window 900-1200, save=1; 5 shots without, 5 with the horn taped on (square, centred on the window), 5 without
     again; compare SNR dB, points and tracked distance per shot (and fps against the Athlon if it's out). Horn helps = several
     dB more and a longer track.
     **Dec 12, horn test done** (`sessions/2026-12-12_1612`, s01301-s01316, .22LR subsonic, Teensy 0.2.14, lat 0.210 / behind 0.254,
     window 900-1200): without 5 shots: 2 read, 7.6 points avg, tracked to 1.6-2.5 m, 15.9 dB; with the horn 6 shots: 4 read
     (1019.6-1032.0 fps), 13 points avg, tracked to 2.4-3.3 m, 14.8 dB; without again 5: 2 read, 8.2 points, to 1.8-2.2 m, 17.0 dB.
     The horn doesn't raise the echo but holds the bullet about twice as far (narrower beam side to side). The no-horn "ok" reads
     (1063.8, 1074.7) sit ~40 fps above the horn's: short tracks read high. Next: try the horn on a rifle (.308, 5.56).
     Replay (`recordings-kept/2026-12-12_22lr_horn/`): with lat 0.13 instead of the measured 0.210, 13 of 16 read (no horn 3/5 and 5/5,
     horn 5/6) vs 8 of 16. Most of the misses were the lat setting: once again the best lat is well under the tape measurement
     (here ~3"). Re-check how lat is measured (radar centre to the bore line, straight across) before the next session.
     Sean: "if using a better number gives a better reading, then change it": BLIPR now has lat 0.130 saved (Dec 12).
  1. Pull the SD card into `recordings/` (s00999 was not a fault: the logs show s01000-s01015 saved later).
  1b. Agreed with Sean: run the ESP32 out of its socket on ~30 cm female-female jumpers, powered by BLIPR (5V, GND,
     GPIO20 = RX from the Teensy, GPIO21 = TX to the Teensy; display/sensors not needed for the test), armed, no shots,
     phone connected and not. Bursts gone = they travel through the air (shield or move the ESP32 in the case);
     still there = they come through the shared 5 V/ground (filter the ESP32's 5 V like the holder's).
  2. A .22 string with the ESP32 **out** (no Bluetooth noise), `set qc=0`, window **950-1200** (`set vmin=950 vmax=1200`),
     to record real echoes. Ammo: CCI Standard Velocity, expected 1000-1100 fps. (Sean, Nov 12: never needs more than
     600-3500 fps overall; tomorrow's testing only 950-1200. The old ~1134 fps I2C line falls inside this window, but
     quiet mode removed it; if 1134 shows up, the ESP32 isn't quiet.)
  3. Tune the quick check (and the broadband trigger) on those real echoes; check whether the shot even triggers.
  4. ESP32 link: plug the ESP32's USB into the Mac to see "Bluetooth link: every X ms"; ask for the fast link only
     during OTA; find out why the slow link didn't hold outside.
  5. Range Book overriding the window/arm on connect; the pre-trigger line rejection in `analyze()`.
  Teensy was left disarmed (arm=0 saved; the ESP32 arms it after setup), window 600-1800, save=1, fs=500000.
- **Nov 12: second opinion (Fable session) and fixes, built and tested on the computer only.** Review notes:
  `sessions/2026-11-11_review_fixes/` holds the before/after `sim_test` and `replay` tables. Teensy 0.2.5: in-band
  trigger (`set band=15`, saved; `band=0` = old trigger), quick check from the trigger frame, line rejection in
  `analyze()` (pre-trigger lines scored against their own level; a track that runs to the capture's end without
  fading, or starts past 8 m, is code 6 "interference", never sent; `set fade=0` off; skipped for `sim`). ESP32 0.2.8:
  the slow-link request is repeated until the phone grants 90 ms or more (90-120 ms, latency 6), 0 dBm while quiet (-12 dBm dropped the phone, Nov 25),
  quiet mode also after a compass calibration. Replay of the 999 Nov 11 recordings: false "ok" reads 611 -> 40, the
  bench fake bullets unchanged; sim: all cases as before, bursts trigger 0/50 (old trigger 50/50). The review's bench
  idea for conducted vs radiated: also count triggers with a USB power bank in the ESP32's own USB-C (the ESP32's
  diode then keeps BLIPR's 5 V out of the radio's current pulses); the jumper test alone is ambiguous if bursts stay.
  Range Book side (stop pushing window/arm on connect) was handed to the Range Book session.
- PCB v1.1 bare boards ordered from PCBWay. Sean is also getting a PCBWay quote for assembled boards
  (files and form answers in `pcb/out/pcba/`, made by `pcb/pcba_files.py`; PCBWay wants the assembly
  drawing as PDF, not PNG). J1-J5 are left empty on those boards.
- J4 (sensor cable): the parts list says a male 1x4 header, but the STEMMA QT-to-pins cable also ends in male pins
  so fit a female 1x4 header or solder the wires (noted in `pcb/README.txt`).
- Sensors: SHT45 plus the DFRobot Gravity 10-DoF (BMI323 + BMM350 + BMP581), which replaced the Adafruit
  IMU and BMP390. It arrived Nov 4: its own Gravity cable ends in female jumper sockets, so a STEMMA QT-to-male-pins
  cable from the SHT45's second port plugs into them (as the build guide says). A pin header on the 10-DoF won't fit:
  its pin row is on a long edge and straight pins plus sockets stand taller than the 20 mm pod.
- Case v0.12 (`case/`; lid screen window 13 mm tall, 1 mm more toward the front, Nov 25; Teensy USB hole 24-32 mm up, Nov 8; left pad corners cleaned up, Nov 9; pod in the 10-DoF layout, `POD_BMP390 = False`). Tripod insert hole 7.15 x 9 mm at
  the estimated balance point; M3 insert holes 7.5 mm deep; power button slot 14 x 10 mm.
- Build guide: the shared doc https://claude.ai/artifact/Cg7tRsb5ndJPPZLUZa3bSN is the main copy (tabs:
  build guide, firmware, sensors, circuit board, wiring). `docs/build_guide/` is a Markdown copy. Claude Code
  can edit the doc through the docs connector (load the docs skill first); keep the Markdown copy in step with it.
  `docs/BLIPR Build Guide.docx` is a Word version (circuit board build), rebuilt by `docs/make_build_doc.py`.
- Open questions: whether Range Book should let him change chronograph settings while BLIPR isn't
  connected (never decided). Ideas for later, including pre-soldered boards for other builders, are in
  `docs/ideas.md`.

## Build and flash

Board packages (arduino-cli): add `https://www.pjrc.com/teensy/package_teensy_index.json` and
`https://espressif.github.io/arduino-esp32/package_esp32_index.json`, then install `teensy:avr` and
`esp32:esp32` version 3.3.x.

Libraries (Library Manager names, one `arduino-cli lib install "<name>"` each: a name it can't find stops the
rest of a combined install): "Adafruit SSD1306" (+ GFX, BusIO), "Adafruit SHT4x Library", "Adafruit BMP3XX Library",
"Adafruit LSM6DS", "Adafruit LIS3MDL", "Adafruit Unified Sensor", "OneWire", "DallasTemperature", plus
DFRobot_Multi_DOF_IMU and DFRobot_RTU from github.com/DFRobot (`arduino-cli lib install --git-url ...` with
`library.enable_unsafe_install` on, or `--zip-path`).

- Teensy: FQBN `teensy:avr:teensy41:usb=serialmtp` (USB type **Serial + MTP Disk (Experimental)**, defines
  `USB_MTPDISK_SERIAL`). Plain Serial (`usb=serial`) works too, without drive mode.
- ESP32: FQBN `esp32:esp32:nologo_esp32c3_super_mini` with **USB CDC On Boot: Enabled** (the default for this board, so no option is needed).
- Build: `arduino-cli compile --fqbn <fqbn> firmware/BliprTeensy` (or `firmware/BliprBLE`);
  upload with `arduino-cli upload -p <port> --fqbn <fqbn> <sketch>`.
- First flash: the Teensy may need its program button pressed; the ESP32-C3 may need BOOT held while RESET
  is tapped. Tell Sean when to press which.
- Bump `FW_VERSION` in the sketch you change (Teensy and ESP32 have separate versions), and add a
  "What changed" entry to `firmware/README.md`. Update `firmware/prebuilt/` when a version is final.

## Talking to the boards

Both run at 115200 baud. Teensy USB vendor ID 0x16C0, ESP32-C3 0x303A (`python tools/blipr_log.py --list`).
Only one program can have a port open: stop the logger before uploading or opening a monitor.

Teensy commands: `stat`, `get`, `set key=value` (vmin vmax fps, lat behind m, cal ppm, snr trig band dB, save 0/1,
arm 0/1, fs Hz, f0 Hz; qc and fade dB, not saved), `arm`/`disarm`, `live` (twice-a-second readout of the radar signal: noise, DC, clipping,
strongest frequency), `rec` (record 100 ms now), `long [s]` (0.2.14: record s seconds without a break to `/shots/longNNN.bin`, read with `tools/long_view.py`), `sim [fps]` (fake bullet on pin 2, amplifier disconnected),
`test`, `time`, `defaults`, `drive [off]`, `reboot`. **Plugging the Teensy into a computer turns on USB drive
mode, which pauses shots**: send `arm` (the logger does) before shooting.

Each shot prints `Shot #N: ok  2701.7 fps (823.48 m/s)` and a line with points, span, SNR, scatter, accel,
tracked distance and processing time, then `saved as s00012.bin` when saving is on.

## A shooting session

1. `python tools/blipr_log.py --note "<ammo, rifle, where BLIPR sits>" --cmd "set save=1"` (add `--live` to
   watch the noise floor). It writes `sessions/<date_time>/teensy.log` and `shots.csv`. To send a command
   while it runs, append a line to that session's `commands.txt`.
2. Sean shoots; if he reads out another chronograph's numbers, record them next to the shot numbers in
   `sessions/<date_time>/reference.csv` (shot,fps).
3. Recordings: `python tools/pull_shots.py <SD card or copied shots folder>` into `recordings/<date>/`.

Safety: Sean is shooting. Never send commands or ask him to handle the hardware while he's on the rifle;
anything that needs him at the bench waits for a break between strings.

## Changing the velocity code (`firmware/BliprTeensy/radar_dsp.cpp`)

Before flashing a change:
1. Build and run `firmware/test/sim_test.cpp` (all simulated cases still read; no false shots on noise).
2. Build `firmware/test/replay` and run it on **every** recording in `recordings/` (and `recordings-kept/`),
   before and after the change. Good shots must stay put (or move toward the reference chronograph);
   report shots gained or lost. Keep the before/after tables in the session folder.
3. Only then flash, and tell Sean what changed in one or two sentences.
`replay --peaks out.csv` gives every frame's peak (time, Doppler frequency, m/s, SNR, used) for plotting.

Known weakness (pre-build review, Oct 29, 2026, https://claude.ai/artifact/XTZ8YEr7pFUwjrV5oKxFYJ): a steady
tone inside the velocity window (converter, clock or Bluetooth interference), even one smaller than the noise,
forms a long flat track that beats the real bullet, so every shot reads the tone's speed. Planned fix, to tune on
the first real recordings: ignore lines already present in the pre-trigger frames, and accept only tracks that
slow down. The same review estimates the bullet echo may be marginal for this radar; check real echo strength in
the first recordings before tuning anything else.

## Git

Commit as Sean (his normal git identity). Keep `recordings/` and `sessions/` out of git (they're large);
copy recordings worth keeping into `recordings-kept/` with a short README line. Push to `main` after each
piece of work so nothing lives only on the laptop.

## This computer

- Mac (Apple silicon, macOS 26). Repo at `~/Claude/Developer/rangebook-blipr`.
- arduino-cli 1.5.1 (Homebrew), teensy:avr 1.62.0, esp32:esp32 3.3.12. DFRobot_Multi_DOF_IMU and DFRobot_RTU
  are git clones in `~/Documents/Arduino/libraries/` (no unsafe-install setting needed).
- Build into `~/Library/Caches/blipr-build/` (`--build-path`) so build files stay out of the repo.
- Nov 1, 2026: both sketches compile (ESP32 777373 bytes); `sim_test` passes, 0/20 false shots.
- Serial ports: Teensy `/dev/cu.usbmodem208996901` (upload port `usb:130000`), ESP32 `/dev/cu.usbmodem1101`
  (on the port Sean used; a charge-only USB-C cable showed nothing at all). The ESP32 prints its startup line
  only once, before a monitor can reopen the port after an upload. Python tools: venv at `~/Library/Caches/blipr-venv`
  (Python 3.12; trimesh, manifold3d, cadquery-ocp, pyserial). A Bluetooth scan from Python crashed (no permission).
