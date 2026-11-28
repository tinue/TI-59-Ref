# Measurement Methods and Units

Summary: Which real units were measured, and how: video, audio, logic analyser, scans, calibration by the error blink.
Scope: TI-59, TI-58, TI-58C, PC-100A
Sources: HW:2026-10/11 (all units below)
Status: measured

The measurements in this repository were made in October and November 2026 while making the Calc-U-59 emulator
match real machines. They are cited as `[HW:<date> <unit>]`.

## Units


| Unit | Model | Notes |
|---|---|---|
| Own TI-59 | TI-59 + Master Library | Normally mounted on a PC-100C (its battery pack is dead). Clock chip TP0335ML, ceramic resonator marked "455". Card reader barely works. |
| Own PC-100A | printer | All printer timings below. Head has dead elements: [PC-100-Timing.md](../Printer/PC-100-Timing.md#the-own-pc-100as-print-head). |
| Unit A | TI-58C (another owner) | Scope videos and blink videos. The same owner filmed a TI-58. |
| Unit B | TI-58C (own) | Logic analyser (Saleae, 12 MHz) on the printer connector, block-timing loop. |
| Unit C | TI-58C (a third owner) | Facebook videos of the error blink and of counter loops only. |

"Instructions" below always means instruction cycles (16 PHI1 pulses each).

## Methods

- **One instruction count per event.** Error blink, Pause and counter loops
  have fixed instruction counts set by the ROM path. Derive a unit's clock
  from its error blink, then normalise that unit's other measurements to it.
  The cause of a deviation (resonator, video timing) does not matter as long
  as one owner's videos share it. On a TI-58C, use a blink from the same
  session and power setup.
- **Exact: count PHI1 cycles between IDLE edges** (both on the printer
  connector), divide by 16. Clock, drift and supply drop out.
- **Video:** crop the display, threshold red pixels per frame (ffmpeg rawvideo
  with `-fps_mode passthrough`, timestamps from ffprobe pts), compare
  rise-to-rise periods (threshold bias cancels), merge dark gaps < 10 ms
  (multiplex flicker). iPhone 60 fps files are real time (they often come out
  30 fps — still real time); slow-motion exports play the first ≈6 s and last
  ≈5 s at 1× (Photos ramp): fit only the uniform middle and calibrate with a
  stopwatch. Rotated or handheld footage: select LED pixels by colour
  (r > 160, g < 30) and drop reflection rows.
- **Run time** of a program = from the key press until the display lights up
  again, as a stopwatch on a filmed calculator shows it.
- **Audio:** 2–8 kHz band envelope, multi-lag autocorrelation for the period,
  fold at the period for the stroke pattern; change-point fit on band-limited
  RMS for card events.
- **Scans:** deskew, fit the dot grid, glyph-match against the font, and check
  the head map ([PC-100-Timing.md](../Printer/PC-100-Timing.md#the-own-pc-100as-print-head)) first.
