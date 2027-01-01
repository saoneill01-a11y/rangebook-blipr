# Ideas for after the first build works

## AMOLED display upgrade (decided: wait until BLIPR is proven at the range)
- Replace the ESP32-C3 SuperMini + 0.96" OLED with a **Waveshare ESP32-S3-AMOLED-1.91** (536x240 RM67162 AMOLED,
  ESP32-S3 16 MB flash / 8 MB PSRAM, BLE 5, two 0.1" headers, 57.5 x 24.5 mm). Avoid the 1.8" touch model (1 mm pads only).
- The main board (v1.1 or v1.2) stays: leave U4 empty and run 8 jumpers from its socket to the S3 board in the lid:
  5V, GND, 3V3 (feeds J4 sensors), GPIO20 (RX from Teensy via R23), GPIO21 (TX via R24), GPIO3 (battery sense),
  GPIO6/7 (I2C SDA/SCL to J4). J3 (OLED) goes unused.
- Firmware: port BliprBLE to the S3; BLE, Teensy link, sensors, battery and OTA carry over; redo the screens with
  Arduino_GFX (colour, higher resolution). Range Book's bundled firmware file switches to the S3 build.
- Case: new lid window and board mounts; base, pod and roof unchanged.
- Power: roughly 50-150 mA for the display vs about 20 mA now; dark backgrounds keep it low.
- Don't use the S3 board's own IMU, SD slot or battery charger (the IMU stays in the pod; power comes from the 18650 shield).

## Pre-soldered boards for other builders (decided: only after BLIPR is proven; Oct 24, 2026)
- Still DIY: no finished units. Builders buy their own radar, Teensy, ESP32, screen, battery holder and sensors,
  and print the case. A board with only passives and sockets isn't a radio device, so no FCC certification question.
- What comes soldered: all resistors, capacitors, D1 and U3; the DIP-8 sockets with the MCP6022s in them; the
  Teensy (2 x 24) and ESP32 (2 x 8) sockets; headers J1-J5. The builder plugs in the Teensy and ESP32, solders the
  ESP32's pins, wires radar / OLED / battery holder / sensors.
- Ways to do it: (1) PCBWay shared project, so people order straight from PCBWay (small credit per order; check
  whether shared projects can include assembly); (2) order a batch of 20-50 assembled and sell them (e.g. Tindie):
  assembly falls to a few dollars a board, but stock and shipping are on Sean; (3) just publish the files in the
  public repo.
- Before any of it: build and range-test BLIPR, and fix anything on the main board first (now v1.2).
- If volume ever goes well past that, a surface-mount version of the board would be cheaper to machine-assemble.
- Cost of a second BLIPR for Sean (Oct 24): about $80-90 (radar ~$45, Teensy $35.50, filament and screws); he has
  spare boards, ESP32, OLED, battery holder, 18650, op-amps, regulator and passives. Sensor kit about $35 more.

## Teensy updates over Bluetooth (decided: later; Nov 27, 2026)
- For builders who need a Teensy update without a USB cable and Teensy Loader (today only the ESP32 updates by Bluetooth).
- Path: Range Book sends the Teensy file to the ESP32 over Bluetooth (like the ESP32 OTA), the ESP32 passes it to the
  Teensy over the existing serial link (GPIO20/21), and the Teensy writes it with FlasherX (Joe Pasquariello's
  library): new program into spare flash, check it, then copy over the old one. ~145 KB, under a minute.
- Risk: power lost during the final copy leaves BLIPR not starting; USB + Teensy Loader always recovers a Teensy
  (its bootloader chip is separate), so USB stays the fallback.
- Work: Teensy (FlasherX receive + check), ESP32 (relay), Range Book chrono (a "Teensy" entry in firmware.json and
  the upload), bench tests including a pulled-power test mid-update.

## Airsoft and air guns (asked by several people; Nov 29, 2026)
- Speed is fine: airsoft runs ~250-550 fps (12-27 kHz Doppler), well inside the radar and amplifier's range. Range
  Book 2.55.79 (dev, Dec 15) has a 150-800 fps button and allows windows down to 100 fps, like the Teensy. The low band has more clutter (ESP32 bursts are strongest below 15 kHz, the lit
  OLED hums near 11.7 kHz / 240 fps), so the trigger may need tuning there.
- The doubt is the target: a 6 mm plastic BB reflects very roughly 20x (~13 dB) less than a metal .22 bullet of the
  same size (.22 echoes: 15-24 dB), so it may sit near the noise. A slow BB stays in view ~3x longer, which helps.
  Metal BBs and lead pellets should be much easier.
- First step: record 5-10 shots each (plastic BB, steel BB, pellet) with `set vmin=200 vmax=700`, look at echo
  strength with `replay --peaks`, then decide on an airsoft preset.
- .177 air rifles (asked Dec 6): 500-1,200 fps is fine for speed, and a
  slower rifle can use Range Book's 150-800 button (2.55.79). A .177 lead pellet is a bit smaller than a .22 LR bullet, so its echo
  should be somewhat weaker (rough guess: half to two-thirds as strong); .22 LR came back clear but without much to
  spare, so a pellet may be near the edge. Set BLIPR close beside the barrel. Test: 5-10 shots, check echo strength.

- BB gun (Sean has an old one; to try): steel BBs, 150-800 button, `set save=1`, BLIPR close beside the barrel, 5-10 shots.
- First outside build (Dec 31, 2026): a builder's breadboard BLIPR, powered by a phone through the Teensy, read 9 of 10 air pistol shots at
  about 150 m/s (490 fps). H&N Finale Match pellets from a match air pistol (so .177);
  muzzle ~10 cm in front of BLIPR, 15-20 cm to the side and about the same above (21-28 cm straight across), window 400-1000, lat/behind left at
  0.10/0.10 (lat is low for that, so readings should be a little low). One shot checked in their own Matlab fit: 150.84 m/s vs BLIPR's 150.97;
  the echo shows for ~20 ms (~3 m of flight). .22, 9 mm and .45 ACP next. They also found the mirrored radar picture.
- Arrows (asked Dec 15): 150-350 fps. Simulated arrows at 100-350 fps all read within ~4 fps through `analyze()`, even with a weak echo
  (a slow target stays in view for metres). Unknown: the real echo (shaft end, nock, vanes), and the string and limbs moving at launch.

- Noise down there (Dec 15, all fs=500k recordings): the battery holder's converter tone wanders with the day, 99-189 fps, 12-21 dB
  (stronger on the receding side); apart from it the floor is ~5-10 dB up below 150 fps, ~1-2 dB up at 200-300, normal from 400. Simulated slow
  shots added to the 20 s bench recording (long004): 150-700 gave no false triggers and read nearly all at 170-350 fps, also with the
  tone moved to ~186 fps; only a very weak echo right on the tone was lost (19 of 40). A trigger with no echo can read the tone (4 of 40).

## BC from time of flight: BLIPR + the sound of steel (Sean's idea; Dec 7, 2026)
- Shot to clang = bullet flight time + the sound's trip back. With the distance, the speed of sound (temperature from
  BLIPR's SHT45) and BLIPR's muzzle velocity, solve for the BC that gives that flight time. Independent of scope clicks.
- No new hardware: Range Book records the phone's mic in the browser; one recording holds the shot and the clang, so
  the gap is good to ~1 ms. BLIPR sends the velocity and temperature.
- Sizes (.308, 600 yd): flight ~0.85 s, sound back ~1.6 s; 1 % BC = ~1.5 ms of flight time.
- Errors: 1 yd of range ~3 % BC (needs a good laser reading); 5 mph wind along the line ~10 ms of sound time, ~6 % BC
  (calm days); 1 F ~1 % BC (the sensor covers it). Averaging shots removes the random part, not range or steady wind.
  Expect about +/-3-5 % BC on a calm day.
- **Two-phone version (better; Dec 7):** a second phone downrange, beside the steel (about level with it, 10+ yd to the
  side behind cover). Each phone times its own gap, so no clock sync is needed (network sync is only good to 5-20 ms):
  bench phone: shot -> clang = TOF + d/c; target phone: clang -> muzzle blast = d/c - TOF (minus the phone-to-steel
  delay, ~1 ms per foot: tape or pace that distance). Difference / 2 = TOF, with the speed of sound and most of the
  wind cancelling (the sound runs one way for each phone). Sum / 2 = d/c, so with the temperature the phones also measure
  the distance (~+/-1 yd; the air downrange can differ from the bench by a few F): a rangefinder is optional.
  Expected: ~1 ms per gap = ~1 % BC at 500 yd; 1 yd of distance ~1.3 % BC. Overall ~+/-1-2 % BC at 500 yd.
  Only for 500 yd or more (at 100 yd, 1 % BC is 0.04 ms of flight time). Could use the Live target phone if it's
  already downrange. Watch for: other shooters' shots in the window, wind noise on the mics, iOS sound processing
  (ask for it off), echoes off berms; show each shot's recording with the marks so Sean can confirm or move them.
- Related asks from Reddit (Dec 7): downrange velocities / BC from radar. BLIPR tracks only ~6 ft; a 60 x 60 mm horn
  (~4" long) might give ~3x that; real 100 yd tracking needs a different radar.

## Acoustic target: hit positions from the bullet's shock wave (Sean's question; Dec 7, 2026)
- **Now its own project: SNAPR** (Dec 7), in `~/Claude/Developer/snapr` (not in this repo). The notes below are the
  first draft; SNAPR's `docs/` has the current design and parts list.
- A supersonic bullet's shock-wave cone reaches 4 sensors around/below the target at slightly different times; the time
  differences, the speed of sound (temperature) and the bullet's speed give where it went through the paper.
- Parts (~$100-200): 4 pressure mics or piezo pickups on a frame, a Teensy 4.1 timing each crack to ~1 us (sound moves
  ~1 mm per 3 us), LoRa radio back to the bench (1,000+ yd; Wi-Fi won't reach), battery, box, frame.
- Range Book: feed the hit positions into Live target (it already draws holes), as an alternative to the downrange
  camera (no mirage problem at long range). BLIPR's muzzle velocity and temperature can help the solve.
- Hard parts: supersonic only (no subsonic 300 BLK or .38s; .308 fine); sensor positions known to ~1 mm; the cone
  solve (published, but needs care for angled or slower bullets); protecting the sensors from bad shots.
- Effort: a few weeks of build and code, then testing; 100 yd is enough to develop it.
- Cost (rough, new parts; Dec 7): target end Teensy 4.1 $36, MAX4466 mic boards 10-pack $16 (4 + 6 spares), LoRa
  board $20-25, 18650 + holder $15, GX12 4-pin plugs 5 pairs $8-10, shielded cable ~10 m $10, perfboard/wire/foam
  covers $8, printed box and pod shells $5, frame $20-50; bench LoRa + ESP32 board $20-25. About $160-200; with an
  AR500 deflector strip ($30-60) ~$190-260. Sean's spares (18650, holder, filament) save ~$20. Store-bought systems:
  several hundred dollars and up.
- Size and misses: the sensors span the frame (e.g. ~1 m / 3-4 ft square); best accuracy (a few mm) inside it. Misses
  outside the paper still reach all four sensors, so they can be placed too, less precisely the further out (roughly
  1-2 cm at ~1/2 m outside, worse beyond); the frame's span, not the paper, sets the useful area.
- Far misses (Dec 7): a .308's crack is loud tens of feet from its path (military shot detectors hear passing bullets
  30+ yd away), so hearing isn't the limit, precision is. With sensors ~3 ft apart, roughly: 5 ft out within ~6",
  10 ft out within ~1 ft, 20-30 ft out direction good but distance only rough. Sensors at the corners (not in a row)
  for high/low as well as left/right; the bullet must still be supersonic (.308 to ~800-900 yd). Range Book could show
  "missed 5 ft right, 4 in low, come left" to get back on paper.
- Sensor pods (Dec 7): a MAX4466-type electret mic + amplifier board (purple, OUT/GND/VCC, gain screw; ~$1-2 each in
  10-packs; avoid MAX9814 boards, their automatic gain shifts timing) in a printed shell with a foam cover. Turn all four
  gain screws to minimum and the same (higher gain = narrower bandwidth = slower, less even timing). The plug's 3 wires
  solder straight on: GX12 4-pin (rain-OK, locking; first choice), 3.5 mm jacks for a prototype, M8 for waterproof.
  Shielded cable 1-2 m each; carry a spare pod. Brain box on perfboard, no PCB.
- Neighbours' bullets get heard too: use BLIPR's shot time and count only a crack arriving at the expected flight
  time after Sean's own shot.

- Boards (Dec 7): a Heltec LoRa board with GPS (ESP32-S3, LoRa, Bluetooth, battery charger; ~$7 more than without
  GPS) at the target and another at the bench, instead of a Teensy. The S3's hardware capture inputs timestamp edges to
  ~1/80 us; an LM339 quad comparator (~$1) turns each mic's crack into a clean edge (a loud crack crosses sooner than a
  faint one: a few mm of extra error). Add a Teensy as the "ears" later only if that isn't tight enough.
- GPS is for time, not position: its once-a-second pulse keeps both boards' clocks within ~1 us, 500 yd apart. Bench
  mic (a spare MAX4466 pod a measured distance from the muzzle, ~1 ms per foot; not the tablet's mic, Bluetooth adds
  tens of ms) hears the shot; the target unit hears the crack: the difference is the time of flight (~0.1 ms). The
  target unit also hears the muzzle blast ~1.3 s later: distance from the speed of sound (~+/-1 yd). With BLIPR's
  velocity: hit position, time of flight, distance and BC every shot, no phones. On paper there's no clang to time
  back at the bench, so BC needs synced clocks (GPS; or sync over LoRa, ~0.05 ms but more fiddly). Hit marking alone
  doesn't need GPS. GPS position (+/-3-5 yd) is too rough for BC.
- Plan (Sean, Dec 7): first a separate small bench box (Heltec + GPS + mic pod) beside BLIPR, Range Book ties them
  together. Down the road: an add-on module that plugs into BLIPR and takes its power (LoRa + GPS on a small board, a
  short cable to the Teensy/ESP32); then the Teensy stamps the shot on GPS time from the radar trigger (no bench mic),
  one box on the bench, and plain BLIPR stays as it is for builders who don't want the target. Watch radio noise: LoRa
  sends only after the shot result (like the ESP32's quiet mode), GPS module clock noise.
- Power: the Heltec charges a LiPo/Li-ion through its USB-C (battery plug "Bat", also a solar input), so no BLIPR-style
  holder/charger board is needed. Target unit: an 18650 (protected cell) in a plain holder wired to the board's
  battery plug, all day (~100-150 mA with GPS). Bench box: a small 1000-2000 mAh flat LiPo, later BLIPR's power.
  Check the plug's polarity against the board's marking before plugging in (LiPo plugs vary).

## Other
- Teensy firmware updates from Range Book (FlasherX via the ESP32 or from the SD card).
- Standalone BLIPR web app (self-hosted PWA), then app-store builds (Capacitor) if others want one.
- Chronograph settings editable before BLIPR connects (sent on the next connection).
- rangebook.org somewhere on the case (maybe the bottom).
