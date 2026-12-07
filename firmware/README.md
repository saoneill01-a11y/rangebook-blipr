# Range Book BLIPR firmware (ESP32 0.2.20, Teensy 0.2.14)

Firmware for Range Book BLIPR (Ballistic Launch Inspection Portable Radar), the DIY radar chronograph. Step-by-step setup and the bench tests are in the
build guide's **Firmware** tab; this file is the quick reference.

| Folder | Board | What it does |
|---|---|---|
| `BliprTeensy/` | Teensy 4.1 | Samples the radar, finds shots, measures muzzle velocity, saves raw captures to the SD card |
| `BliprBLE/` | ESP32-C3 SuperMini | Bluetooth link to your phone, the OLED screen, the battery gauge, the optional sensors |
| `prebuilt/` | both | Ready-made files if the Arduino IDE gives you trouble (see below) |
| `test/` | your computer | The shot simulator (`sim_test.cpp`) and `replay.cpp`, which runs the SD card's raw recordings through the velocity code (not needed for the build) |
| `PROTOCOL.md` | | The Bluetooth interface, for Range Book and for testing with nRF Connect |

## Arduino IDE setup (once)

1. Install Arduino IDE 2.x.
2. File > Preferences > Additional boards manager URLs, add (one per line):
   - `https://www.pjrc.com/teensy/package_teensy_index.json`
   - `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. Boards Manager: install **Teensy** (by Paul Stoffregen) and **esp32** (by Espressif, version 3.3.x).
4. Library Manager: install these, and accept the extra libraries each asks for (Adafruit GFX, Adafruit BusIO, Adafruit Unified Sensor):
   - **Adafruit SSD1306** (the screen)
   - **Adafruit SHT4x**, **Adafruit BMP3XX**, **Adafruit LSM6DS**, **Adafruit LIS3MDL** (the optional sensors)
   - **DFRobot_Multi_DOF_IMU** and **DFRobot_RTU** (the DFRobot 10-DoF compass/level/pressure board). If Library Manager
     doesn't list them, download each as a ZIP from github.com/DFRobot/DFRobot_Multi_DOF_IMU and github.com/DFRobot/DFRobot_RTU
     (Code > Download ZIP) and add them with Sketch > Include Library > Add .ZIP Library.
   - **OneWire** (by Paul Stoffregen) and **DallasTemperature** (by Miles Burton) (the optional ammo probe)

   The sensor libraries are needed to compile even if you never fit the sensors; the firmware skips any sensor it doesn't find.
   The Teensy libraries (ADC, SD, EEPROM) come with the Teensy package.

## Board settings

| | Teensy | ESP32-C3 |
|---|---|---|
| Board | Teensy 4.1 | Nologo ESP32C3 Super Mini (or ESP32C3 Dev Module) |
| USB Type / USB CDC On Boot | Serial + MTP Disk (Experimental) | Enabled |
| CPU Speed | 600 MHz | (default) |
| Serial Monitor speed | any | 115200 |

With the Teensy set to **Serial + MTP Disk**, the SD card shows up on the computer as a drive (see below). Plain **Serial** also works; you just don't get the drive.

## Commands

Type these in the Teensy's Serial Monitor (or send them over Bluetooth, see PROTOCOL.md):

- `help`, `stat`, `get`
- `set vmin=1500 vmax=3500`: only accept speeds in this window (fps)
- `set lat=0.10 behind=0.10`: radar's sideways offset from the bore and distance behind the muzzle (metres)
- `set cal=0`: calibration in parts per million (+1000 reads 0.1 % faster)
- `set band=15`: in-band trigger level (dB; `band=0` = the old whole-block trigger at `trig`); `set qc=11` quick check,
  `set fade=6` interference check (both dB, 0 = off, not saved)
- `set hold=1500`: ms after a shot before the next trigger (not saved)
- Settings outside sensible ranges are refused (for example `vmin` and `vmax` 100 to 5,500 fps with `vmin` below `vmax`, `f0` 23.9 to 24.4 GHz)
- `arm` / `disarm`, `live`, `rec`, `sim 2800`, `test`, `defaults`, `reboot`
- `drive` / `drive off`: USB drive mode (below; it turns on by itself when you plug into a computer)
- `time 1792480000`: set the clock (Range Book does this every time it connects), so raw recordings have the date and time

ESP32-only commands: `STATUS`, `SYNC n`, `STRING`, `UNITS fps|mps`, `BATV 3.97`, `BRIGHT 0-4`, `THEME 0-3`, `INVERT 0|1`, `FLIP 0|1`, `QUIET 0|1`, `ANIM 0|1`, `LEVEL` / `LEVEL OFF`, `COMPASS CAL START|STOP`, `COMPASS MATCH deg`, `COMPASS OFFSET deg`, `COMPASS REVERSE 0|1`, `COMPASS ROT 0|90|180|270`.

## What changed in Teensy 0.2.14 (Dec 6, long recording)
- `long [seconds]` (default 20, 1-120): records the radar without a break straight to the SD card as
  `/shots/longNNN.bin` (2 MB a second), with no trigger, then goes back to listening. For bullets too faint to set off
  the trigger (5.56, Dec 6: 0 of 4, and none of the captures held the shot): start it, fire within the time, and the
  shot is surely on the card. A timer interrupt empties the ADC buffers while the SD card writes, and the end of the
  recording prints blocks lost, overruns and the worst SD delay (all should be 0; if not, try another card).
  File: a 512-byte JSON header (`"fmt":"blipr-long1"`; vmin/vmax in fps here), then chunks of 8 blocks of I followed by
  8 blocks of Q (1024 uint16 samples per block); lost chunks are zeros. `tools/long_view.py` lists bullet-like events,
  draws a spectrogram (`--plot <s>`) and cuts an event into a normal capture for `firmware/test/replay` (`--cut <s>`).
  Checked on the computer only (a test file stitched from real Dec 6 captures with a .308 echo in it: found as the top
  event, and its cut replays at 2791.8 vs 2790.1 from the original capture). radar_dsp.cpp unchanged.
- Bench, Dec 6 (32 GB A1 card): growing the file as it went lost most of a 10 s recording (the card stalled up to 1.6 s),
  so the file's space is now reserved first (SdFat `preAllocate`), and the buffer-emptying timer starts before the file is
  opened. Then 10 s and 20 s recordings: 0 blocks lost, 0 overruns, worst SD delay 18 ms (the ring holds ~160 ms).

## What changed in Teensy 0.2.13 (Dec 6, rifle "noisy" limit 3.5 m/s)
- Fast-bullet mode accepts a track's scatter up to 3.5 m/s (was 2.5). Live .308s with strong echoes were held back as
  "noisy" at 2.51 and 2.73 m/s; the one bad .308 track today scattered 4.9. Replay of all 1,175 recordings: one shot
  gained (s01150, 2797 vs the Athlon's 2801), nothing else changed; sim_test unchanged, 0 false shots.

## What changed in Teensy 0.2.12 (Dec 6, keep missed rifle shots)
- `set keepns=1` (not saved, off after a restart): in a fast window, a trigger with no signal is saved to the SD card too
  (printed as "kept as s#####.bin"), still not counted, shown or sent. On the first live .308 strings about half the
  shots were "no signal" or never triggered, and those captures weren't kept, so they couldn't be studied.

## What changed in Teensy 0.2.11 (Nov 29, no "no read" from radio bursts)

At home with a rifle window, BLIPR triggered 4-6 times a minute and showed "no read" each time: the ESP32's Bluetooth
radio bursts (advertising while unconnected, or answering Range Book while its settings were open) set off the
fast-mode trigger (10 dB). Connected and left alone: 0 in 3.5 min. Now a trigger that finds nothing bullet-like at
all ("no signal") is never shown on the screen or sent (so it can't land in a string later either). In a fast window
it isn't counted or saved, and BLIPR listens again at once instead of after 1.5 s. "Weak", "noisy" and "short" still
show: those can be real bullets. Range Book 2.55.42 also pauses BLIPR while its settings are open. The velocity code
is unchanged.

## What changed in Teensy 0.2.10 (Nov 29, fast-bullet mode for rifles)

The first rifle shots (Nov 29) read nothing: a .308 at 2766 fps gives a clear ~20 dB echo, but only for 1.5-2 ms
(~1.5 m), shorter than one 4 ms analysis frame, and the trigger fires ~2 ms into it. When the velocity window starts
at 1,500 fps or more, the analysis now uses 0.5 ms frames every 0.13 ms from 10 ms before the trigger to 35 ms after
it, accepts tracks of 12+ frames over 1 ms or more (median SNR 12.5 dB+, scatter under 2.5 m/s), and the in-band
trigger uses at most 10 dB. Slower windows work exactly as before: replaying all 2,151 recordings changes only the
Nov 29 .308 ones (2 of the 4 clear shots now read, 9-13 fps under the Athlon at the measured offsets), with no new false
reads in fast mode. `sim_test` has new rifle cases with a short echo (all 20/20, about 4 fps low when the trigger
is 2 ms late) and fast-mode noise checks (0/50). Before/after tables: `sessions/2026-11-29_fast_mode/`.

## What changed in Teensy 0.2.9 (Nov 27, from the .38 Special string with the Athlon)

- After each shot BLIPR now waits 1.5 s before it can trigger again (was 0.25 s). On Nov 27 two false shots at
  ~1135 fps came ~0.5 s after re-arming, both times while the ESP32 was drawing the shot on its screen (the old
  +55.7 kHz I2C line, `recordings-kept/2026-11-27_38spl_athlon/` s01062, s01066). `set hold=<ms>` changes it
  (0-10000, not saved; back to 1500 after a restart). The velocity code (`radar_dsp.cpp`) is unchanged.

## What changed in Teensy 0.2.8 (Nov 26, from the first real .22 echoes)

The first live .22 string (CCI Standard Velocity) triggered every time and showed a clean, strong echo (15-24 dB) that
lasts only ~6-8 ms (~2 m of flight), but every shot read "weak". Changes in `radar_dsp.cpp`:
- Frames every 256 samples (was 512): twice the points from the same short echo. MAX_FRAMES 384.
- The analysis looks 10 ms before the trigger (a .22 has no muzzle blast, so the in-band trigger fires on the echo
  2-4 ms after the muzzle), and the line-rejection reference ends before that. If the track starts more than 1 ms
  before the trigger, the muzzle time is found from the echo's angle climb (v X / R).
- Tracks shorter than 6 ms get an assumed slow-down (0.35 x v per second) instead of a fitted one.
- A track shorter than the old rule (3 ms, out to 2 m, now 11 points) is accepted if it has 7+ points, starts within
  1 m of the muzzle, reaches 1.2 m and has a median SNR of 14 dB or more.
- Quick check off by default (`set qc=11` turns it on): it dropped 2 of the 5 real shots.
Results: the .22 recordings read 4 of 5 (992, 1029, 1029, 1042 fps; Sean's Athlon, same gun and ammo: 980-1041, avg
1017). Simulations: every case within ~1.5 fps of before, weak .22-like echoes read far more often (5 counts: 17/20,
was 2/20), no new false shots. Bench recordings: 48 false reads (was 40), the extra ones at 340-420 fps or the old I2C
lines. Tables in sessions/2026-11-26_22lr_analysis/.

## What changed in ESP32 0.2.20 (Nov 26)

- `LEVELCHK 0|1` ("Disable the level" button in Range Book's chronograph settings; saved; config "lvl"). Off, for shooting at an
  angle: no level screen at power-up and no re-level after shots; the heading reference just follows the compass.
  The LEVEL command (the Re-level button) still shows the level.

## What changed in ESP32 0.2.17-0.2.19 (Nov 25)

- 0.2.19: after a shot the sensors are read 15 times in a row, so the smoothed level and heading show the full tilt
  or turn (one reading showed only a fifth of it, so the check never fired).
- 0.2.18: test shots also run the after-shot level check (so it can be tried on the bench).

- After each shot BLIPR checks it hasn't been knocked: tilted more than 1 degree, or turned more than 5 degrees from
  the heading it had when it was last levelled, and the level comes back on its screen (disarmed) once the shot has
  been shown, then READY and quiet. That also updates the heading in the app. The weather screen shows only at
  power-up; LEVEL from the app (now "Re-level and update the heading") goes straight to READY after the level.

## What changed in ESP32 0.2.15 and 0.2.16 (Nov 25)

- 0.2.16: after the level, the screen shows the weather for 10 s (with sensors fitted), then READY for 2 s, then BLIPR
  arms and goes dark. BLIPR stays disarmed until then, so those screens can't set off a false shot. After a shot the
  screen shows the string (n, avg, SD, ES) instead of the weather; the app has the weather.
- 0.2.15: `SHOW s` sets how long a shot stays on the screen (1-60 s, 0 = until the next shot; saved; config "show").
  Range Book's chronograph settings have it as "Show each shot for". A lit screen adds noise (bench: rms 7.8 -> 12.2
  counts and a ~11.7 kHz tone), so 3 s is the default.

## What changed in ESP32 0.2.14 (Nov 25)

- While quiet, a shot shows on the screen for 3 s (was 1.5 s), then it goes dark. Screen redraws read as false
  shots, so none happen between shots.

## What changed in ESP32 0.2.11-0.2.13 (Nov 25)

- 0.2.12: Bluetooth firmware updates no longer stop part-way ("update stopped (not started)"): the 20 s stall check
  could see a negative time and cancel a running update. 0.2.13 is the same code, used to test a real update.
- 0.2.11: logs on USB why a Bluetooth link dropped and why the ESP32 last restarted, and update progress every 10%;
  the screen redraws once a second (not ten times) during an update.

## What changed in Teensy 0.2.7 and ESP32 0.2.10 (Nov 25)

- Teensy: `live <Hz>` also shows the strongest line above 10 kHz and the strength of the tone at `<Hz>` (dB over the
  median), for hunting interference. Velocity code unchanged.
- ESP32: while quiet, loop() rests 2 ms per pass. Spinning flat out, its current draw showed up at the radar as a
  steady ~114 kHz tone (2322 fps; gone with the ESP32 held in reset).

## What changed in Teensy 0.2.6 and ESP32 0.2.9 (Nov 25, first bench test of 0.2.5/0.2.8)

- ESP32: while quiet, only a shot (and BRIGHT) lights the screen, for 1.5 s. The app's commands on connect (UNITS,
  SYNC, STRING) each redrew it, and each redraw read as a false shot at ~1136 or ~1697 fps (8 of them after
  connecting). Radio at 0 dBm while quiet (-12 dBm kept dropping the phone). Prints a line on each phone
  connect/disconnect.
- Teensy: the SD card is shared with the computer (MTP) only in drive mode; with the new Mac reading it while armed,
  saves failed ("SD card problem").
- Bench, armed, no shots: no phone 0 triggers in 2 min; phone connected 0 shots and 1 dropped trigger in 5 min,
  window left at 600-1800 by Range Book 2.44.2.

## What changed in Teensy 0.2.5 and ESP32 0.2.8

From the second-opinion review of the first live fire (Nov 11): the trigger listened mostly where the Bluetooth noise
is, the quick check started too late for a weak .22 echo, the analysis could lock onto steady lines, and the phone
didn't always accept the slow Bluetooth link.

- Teensy, **in-band trigger** (`set band=15`, saved; `band=0` goes back to the old whole-block trigger, which `trig`
  still sets). Each block, the last 4 ms get an FFT and every frequency inside the velocity window is compared with
  its own usual level and with its neighbours (`rdsp::Processor::bandScan`). A bullet is a new narrow line there;
  Bluetooth bursts (broadband, mostly low-pitched) and steady lines aren't. Simulated: bursts that set off the old
  trigger 50 of 50 times set off this one 0 of 50; a .22 echo of 5 counts at 1 m still triggers 19 of 20. On the 999
  Nov 11 recordings (window 600-1800) it fired at the original burst trigger in 9. `stat` shows how long the check takes per block;
  `live` shows its reading.
- Teensy, **quick check starts at the trigger** (`CONFIRM_FIRST` 2 -> 0): a weak echo is strongest right at the
  muzzle. Simulated .22 at 8 counts: passes 20 of 20 (was about 3 of 20).
- Teensy, **line rejection in the analysis**: a line already there before the trigger is scored against its own
  earlier level, so it can't pass for the bullet; a track that runs to the end of the capture without fading, or
  that starts more than 8 m out, is "interference" (result code 6, not sent to the phone). `set fade=0` turns
  that check off (not saved; back to 6 dB after a restart); captures set off by `sim` skip it (the bench tone
  doesn't fade). Nov 11 recordings: 611 read "ok" before (almost all Bluetooth and I2C lines), 40 now. The seven
  bench fake bullets (s00001-s00007) read the same to 0.1 fps; every simulated shot reads within 0.15 fps of before.
- Teensy default speed window is now 600-3500 fps (was 300-4500; only after `defaults` or on a fresh board).
- Teensy settings gained `band` (EEPROM layout version 2; older settings are kept and `band` added).
- ESP32 0.2.8: the slow-link request is repeated (every 5 s, then every 30 s) until the phone reports a link of
  90 ms or more; the slow numbers have more margin (90-120 ms, latency 6, 6 s timeout). While quiet the radio
  transmits at 0 dBm instead of +9 dBm (0.2.9: -12 dBm kept dropping the phone). Quiet mode now also starts when a compass calibration or a failed
  update ends after setup.
- Not tested on the hardware yet. Tune `band`, `qc` and `fade` on the first real echoes (the review's estimate
  of the real .22 echo is rough: about 3 counts at 1 m, maybe 1-10).

## What changed in Teensy 0.2.4

- `set qc=<dB>`: the quick check's threshold (default 11; `qc=0` turns it off and records every trigger, for
  collecting real shots while the check is tuned). Not saved: back to 11 after a restart.
- Each shot's printout adds the quick check's result (line strength, frequency, frames).

## What changed in Teensy 0.2.3 and ESP32 0.2.7

- Teensy: a quick check after every trigger (`rdsp::Processor::confirm`). About 18 ms after the trigger it looks for a
  narrow line inside the velocity window that wasn't there before the trigger and holds in at least 2 of 6 frames. Bursts
  (the ESP32's Bluetooth radio set off false shots twice a second on the first build) and steady interference lines
  are dropped in milliseconds instead of keeping BLIPR busy ~0.5 s with a full capture. `stat` shows "dropped
  triggers". A capture that only just passed and then didn't measure isn't sent to the phone. On the Nov 11
  recordings it rejected all 478 Bluetooth false triggers and passed every fake-bullet capture; the velocity code is
  unchanged (all 999 recordings replay to the same speeds). `replay` and `sim_test` print the quick check too.
- ESP32 0.2.7: while quiet, Bluetooth slows down: connected, the phone is asked for a ~120 ms interval with latency 15
  (the ESP32 wakes about every 2 s when idle; shots still go out within ~120 ms); not connected, it advertises every
  ~1 s. Fast again for setup and firmware updates. Bench, armed, no shots: 0 false shots and 0-29 dropped triggers a
  minute (before: about 2 false shots a second).

## What changed in 0.2.6 (ESP32 only; the Teensy stays 0.2.2)

- Quiet mode (`QUIET 1`, the default): after setup (the level held, or 60 s, or 3 s without a level sensor) the screen
  goes dark and the ESP32 stops all screen and sensor traffic while it waits for shots. On the first live fire that
  traffic set off false shots twice a second and read as a steady ~1134 fps. After each shot the sensors are read once
  and the result shows for 5 s. The Teensy is held disarmed during setup and armed when the quiet starts.
  `LEVEL` starts setup again; `QUIET 0` keeps the screen and sensors on (bench work).

## What changed in 0.2.5 (ESP32 only; the Teensy stays 0.2.2)

- The screen and sensors (I2C) run at 250 kHz instead of 400/100 kHz. The radar wires picked up the bus clock, and
  with the Teensy at 500 kS/s (`set fs=500000`, used on the first build to move the battery holder's converter tone
  out of the way) both old speeds showed up as a false track near 2035 fps. 250 kHz lands outside the velocity window.

## What changed in 0.2.4 (ESP32 only; the Teensy stays 0.2.2)

- The screen is turned 180 degrees so it reads the right way up in the case (it was upside down on the first build).
  `FLIP 0` turns it back; the choice is remembered.

## What changed in 0.2.3 (ESP32 only; the Teensy stays 0.2.2)

- Sensor kit: the DFRobot Gravity 10-DoF IMU (SEN0696: BMI323 accelerometer, BMM350 compass, BMP581 pressure) is supported
  and is now the recommended board. It replaces both the Adafruit LSM6DSOX + LIS3MDL board and the BMP390; the 9-DoF version
  (SEN0694, no pressure) works too. It's found automatically at I2C 0x4A-0x4D (set its switch to I2C). Pressure comes from it
  when it's there, otherwise from a BMP390. The older Adafruit boards still work.
- The firmware assumes the DFRobot board sits in the sensor pod as the case files have it: holes at the front, plug at the
  back, parts up. On the first minute sitting still it works out which way its accelerometer reports gravity and remembers it.
- `COMPASS REVERSE 1` (Turns backwards in Range Book) now works with any compass, including one with a level sensor: if the
  heading goes down when you turn the unit clockwise, turn it on, then Match my phone again.

## What changed in 0.2.2

- New name: **Range Book BLIPR** (Ballistic Launch Inspection Portable Radar). The Bluetooth name is now RB BLIPR (was RB Chrono), the sketches are `BliprTeensy` and `BliprBLE`, and the SD card shows up as BLIPR SD. Range Book finds it by its Bluetooth service, so the name change doesn't affect connecting.
- Teensy: USB drive mode. With USB Type "Serial + MTP Disk", the SD card shows up on the computer as a drive; it turns on by itself about a second after the Teensy is plugged into a computer (shots pause, the screen shows PAUSED) and off 3 seconds after unplugging. `drive` refreshes the file list, `drive off` or `arm` resumes shots while plugged in.

Needs circuit board v1.1 (or the matching hand wiring): the serial link moved.
- Teensy: the link to the ESP32 is now **Serial8** (pin 35 TX8 to ESP32 GPIO20, pin 34 RX8 from ESP32 GPIO21), each through a 1 kOhm resistor. On board v1.0 or the old wiring it was Serial1 (pins 1 and 0); 0.2.2 won't talk over those.
- Teensy: the radar frequency default is now 24.150 GHz, the K-LC5's typical value (it can be anywhere from 24.050 to 24.250 GHz, so readings can be up to about 0.5 % off until you set `cal` once against another chronograph).
- Teensy: `set` refuses values outside sensible ranges.
- ESP32: each stored shot keeps the Teensy boot id it was measured under, and the stored shots are cleared when the Teensy restarts, so `SYNC` can never re-send old shots as new ones.
- ESP32: `TEST` shots still show on the screen but no longer count in the string's average, SD and spread.
- ESP32: compass calibration no longer guesses the vertical axis from a flat turn (it keeps the old vertical values unless you also tipped the unit well over), and scales against the two horizontal axes only.
- ESP32: `COMPASS REVERSE` is ignored when the accelerometer is fitted (the accelerometer already knows which way is up). `COMPASS ROT` is counter-clockwise seen from above.
- ESP32: the battery gauge expects the 10 kOhm resistor at the cell's + tab (divider ratio 2.1). `BATV` calibration still fine-tunes it.
- ESP32: the settings message can no longer overrun its buffer.
- ESP32: screen looks. `THEME 0`–`THEME 3` (or Range Book's chronograph settings › Look) picks Classic, Big number, Stats (a smaller number with the whole string beside it) or Retro (the old blocky font); `INVERT 1` shows dark text on a lit screen. Both are remembered.
- ESP32: the big text on the screen (the velocity, BLIPR, READY / PAUSED, NO READ, NO RADAR, UPDATING, the LEVEL box) uses a smooth font (FreeSans Bold, part of the Adafruit GFX library) instead of the 5x7 font scaled up. The small text stays 5x7, which is already sharp at its own size.
- ESP32: at power-up a bullet flies across the screen and writes "BLIPR" behind it, then the screen blinks once (about 2 s), before the bubble level.
- ESP32: firmware updates over Bluetooth. Range Book (chronograph settings › Firmware) sends the new firmware in numbered pieces to a spare slot; the board checks each piece's place and the whole file's MD5, switches on the next restart, and keeps the new firmware only after it has run for 15 s (if it crashes or resets sooner, it goes back to the old one). The first 0.2.2 has to go on with the USB cable; after that, Range Book can do it. The Teensy is still updated over USB.
- ESP32: `ANIM 1` (or the switch in Range Book's chronograph settings) plays a short version after each good shot: the bullet crosses the screen and writes the velocity behind it, then the screen blinks. Off by default; `ANIM 0` turns it off. Bluetooth and the radar link keep working while it plays.
- ESP32: with the level sensor fitted, the screen shows a bubble level for 60 s after power-up (and on `LEVEL`). It goes back to the normal screen once it has been level within 0.5 degrees for 3 s, when a shot comes in, or on `LEVEL OFF`.

## What changed in 0.2.1

- ESP32 only: `COMPASS ROT` tells it how the IMU board is turned on its mount, so the level and compass read right whichever way the board went in. Range Book sets it from the chronograph's settings.

## What changed in 0.2.0

- The screen, battery gauge and Bluetooth all live on the ESP32 (wiring v0.4); the Teensy only does the radar.
- Clock: the app sets it on connect; `log.csv` and each recording's header carry the date and time.
- Screen brightness (`BRIGHT`).
- Optional sensors on the ESP32's I2C bus (SHT45, BMP390, LSM6DSOX + LIS3MDL) and an ammo probe (DS18B20 on GPIO10), all found automatically; readings on the new Sensors characteristic and on the screen. See the build guide's **Sensors** tab.

## Getting the recordings off the SD card (USB drive mode)

You don't need to open the case or take the card out.
1. Switch the chronograph on (the Teensy runs from the battery; the USB cable only carries data), then plug a USB cable from the Teensy's port into the computer.
2. On Windows, open File Explorer: under This PC there is a device called **Teensy** with a storage called **BLIPR SD**. On a Mac, install **OpenMTP** (free) and open it. On Linux, most file managers show it.
3. Nothing to type: about a second after it's plugged into a computer, the Teensy goes into drive mode by itself. Shot detection pauses and the chronograph's screen shows PAUSED.
4. Copy the `shots` folder and `log.csv` to the computer. Each recording is about 320 KB, so 100 of them are about 32 MB; MTP is slower than a card reader, so a big folder can take a minute or more.
5. Unplug the cable. About 3 seconds later the chronograph is listening for shots again. A USB charger or power bank doesn't count as a computer, so it won't pause anything.

Notes:
- The file list on the computer is read when you plug in. If you record something while plugged in (for example `rec`), type `drive` to make the computer re-read it.
- Bench testing over USB: `sim` and `arm` switch drive mode off, so the fake-bullet tests still work while plugged in. `drive off` does the same. It comes back the next time you plug in.
- Deleting files from the computer works too, but copy them first.
- MTP support in the Teensy package is marked experimental by PJRC. If the drive doesn't appear, unplug and plug in again, or use the card reader.

## Prebuilt files

Current: Teensy 0.2.9 and ESP32 0.2.20 (Nov 27, 2026). `BliprBLE.app.bin` is the same file Range Book ships for
Bluetooth updates (780544 bytes, md5 aac87886042cb86a6981281b70e53d8a).

- `prebuilt/BliprTeensy.hex` (built with USB Type Serial + MTP Disk): open the Teensy Loader app (installed with the Teensy package), File > Open HEX File, press the Teensy's button.
- `prebuilt/BliprBLE.app.bin`: the app image alone, the file Range Book sends for a Bluetooth update (not for the web flasher).
- `prebuilt/BliprBLE.merged.bin`: flash with the web flasher at https://espressif.github.io/esptool-js/ in Chrome (address 0x0).

## Raw capture files (SD card, `/shots/`)

`sNNNNN.bin` = a 512-byte text header (JSON: sample rate, settings, result) followed by `n` I samples and
then `n` Q samples, each a 16-bit little-endian number (0 to 4095). `log.csv` has one line per capture.
Send these files to Claude to tune the shot detection.
