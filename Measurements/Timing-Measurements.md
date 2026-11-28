# Timing Measurements: Error Blink, Pause, Loops

Summary: Measured error-blink, Pause and counter-loop times on real units, and why the PC-100 printer changes them (KP tied to D0).
Scope: TI-59, TI-58, TI-58C
Sources: HW:2026-10-19..24 (own TI-59, TI-58 and unit A videos, unit B), SLADKY-HW
Status: measured

Units and methods: [Methods-and-Units.md](Methods-and-Units.md). The keyboard side of the printer line:
[Keyboard-Matrix.md](../Keyboard/Keyboard-Matrix.md).

The PC-100C ties **KP to D0** (printer present), and `KEY […] ALL` samples
digit 0 like any other row. On a TI-59 or TI-58 with a printer, the idle
loop's arming scan (`0657`) stops at "row 0" on every pass, the confirmation
scan (`065A`, after `WAIT D14`) finds it again one sweep later, and the row
guard (`065C`–`0660`) discards it: two extra digit sweeps per idle pass. The
steady idle pass is 9.0 ms stand-alone and 18.0 ms with a printer (TI-59). The
ROM comment at `062F` had already suspected this. In run mode the ROM polls
`KEY [P]` at `068C` on every step dispatch and, with a printer present, runs
`068E`–`06A1` (protection check, `WAIT D0` + `KEY [P]` for the TRACE switch,
flag 9): +288 instructions per counter-loop pass (+6%).

So **compare a TI-59 that sits on the PC-100C with a printer-attached
simulation**; without it everything looks 2–6% fast. `WAIT` releases at once
(no minimum number of executions) on all three models — a "WAIT minimum" read
from the HOLD pipeline in US 3,900,722 was tried and dropped.

## Own TI-59 (455 kHz part, 453.3–453.5 kHz measured)

| Measurement | Real | Emulator |
|---|---|---|
| Error blink on the PC-100C | 0.899 s (dark 0.456, lit 0.444) | 0.897 s |
| Error blink stand-alone (video IMG_2099) | 0.4488 s | 0.447 s |
| Logic analyser, stand-alone blink | dark 0.230 + lit 0.217 s; dark phase clean 885.1 Hz D12, lit phase D12 intervals ≈2.46/1.94/4.54 ms | dark 226, lit 222 ms; 2.40/1.98/4.52 ms |
| Pause interval (10 × Pause) | 0.459 s | 0.457 s |
| `1 SUM 00 RCL 00 Pause GTO 000`, 1-/2-digit count | 0.7689 / 0.7783 s | 0.7688 / 0.7778 s |
| same with two Pauses | 1.2288 / 1.2389 s | 1.2270 / 1.2382 s |
| dark gap between consecutive Pauses | ≈0.045 s | 0.041 s |
| `0 STO 00`, loop + 5 × `lnx INV lnx` (counts 10–22) | per-number periods at ratio 0.9997 ± 0.0033 to the emulator, same data-dependent pattern | |
| ML-01 self-test (`Pause Pgm 01 SBR = R/S`), Pause going dark → "1." | 15.476 s | 15.526 s (+0.3%) |
| Label search to step 957 (`0 Op 17`) | 1.82 s | 1.76 s (printer not rechecked) |

Always split counter-loop periods by digit count: the step from 1 to 2 digits
is real (the run-mode display rebuild does one more iteration, SUM's ADD
aligns exponents once, `WAIT Dn` counts shift with the new digit phase).
During the ML-01 self-test the printer is audible ≈0.7 s before the display
returns (it prints MASTER, then 1.).

The real TI-59's error-blink digits get a bit dimmer left to right, with no
flicker (user's observation).

A card inserted while the TI-59 sits idle, with no key pressed, starts the
motor and is read (idle loop → `0459` → `045D` read → `053F`): confirms the
card switch on D10.

## TI-58 (unit A's owner)

Stand-alone error blink 0.684 ± 0.004 s (filmed in a reflection; lit ≈0.28,
dark ≈0.40 s). Later blink videos (30 fps, 26–44 periods, fit SE ±0.1 ms):
plain 0.6801 s, on the printer 1.2122 s. Printer/plain ratio 1.7824, emulator
1.7829.

The TI-58 has **D7–KR wiring** (Sladký: "Reader detection: no D7-KR
connection (TI-59 mode)") and digit 10 open, since it has no reader. KR at
digit 7 is read only at `0459` (`WAIT D8` + `TST.BUSY`, TI-59 ROM), reached
from the idle card poll at `0640` when D10 reads open. With that wiring the
emulator gives 8,175 instructions = 0.681 s at 384 kHz (lit 0.278, dark
0.403): matches. The TI-58C ROM never probes digit 7 and uses digit 10
itself (a switch there breaks the blink: 59,920 instructions).

## TI-58C

Unit A blink videos: plain 0.9185 s, printer 0.7234 s, ratio 0.7876
(emulator 0.7857; the two videos were 11 h apart). Unit B: printer 0.71399 ±
0.0001 s, stand-alone with battery pack 0.90901 ± 0.0001 s, ratio 0.7855
(emulator 0.7857, 0.03%). This confirms the KP-at-D10 printer model on the
TI-58C, including it blinking faster with a printer.

Pause on the TI-58C is short: lit ≈0.122 s per Pause (unit C, a loop with two
Pauses), against a 0.459 s Pause interval on the TI-59.
