# PC-100 Printer Timing

Summary: Line and feed busy times in instruction cycles, the clock-locked printer, dot timing inside a line, darkness, and the measured head's dead elements.
Scope: TI-59, TI-58C (measured), TI-58 (same ROM as the TI-59)
Sources: HW:2026-10-24 audio, HW:2026-10-25 scans (own PC-100A, own TI-59, unit B)
Status: measured

Measured on the own PC-100A, from audio recordings (2026-10-24) and scans of
printouts (2026-10-25), with the own TI-59 (453.5 kHz) and unit B (≈394.3
kHz). No difference from a PC-100C is expected.

## The printer counts the calculator's clock

PHI1 is on the printer connector, and the PC-100's timing follows it:

- Dot-row strokes inside a printed line (≈7 per line): 35.9 ms on the TI-59,
  41.3 ms on the TI-58C, ratio 1.150 = the clock ratio 453.5/394.3 exactly;
  ≈508 instruction times each. Folded stroke profiles match on a phase axis
  (r 0.79), not in ms (0.64): no visible fixed-time part.
- Paper motor hum while ADV is held: clean harmonic series, f0 146.77 Hz
  (TI-59) / 128.20 Hz (TI-58C), ratio 1.145. Held ADV gives continuous sound,
  no line boundaries; the only slow periodicity is sidebands at f0/14 (95.4 /
  109.2 ms, likely one gear revolution).

So BUSY times are fixed **instruction counts**, the same on every model.

## Line and feed

The ROM does not wait after `PRT.GO`/`PRT.FEED`: it carries on and polls
`TST.BUSY` right before its next print operation (last poll → print: List 186,
Prt 54, Adv 2 instructions). Loop period minus the ROM's own work after the
last `TST.BUSY` = the printer's cycle:

| Loop | TI-59 period | TI-58C period | Printer cycle TI-59 / TI-58C |
|---|---|---|---|
| List (empty program) | 307.0 ms | 356.9 ms | line 4165 / 4212 |
| `1 SUM 00 Prt GTO 000` | 297.9 ms | 342.9 ms | line 4168 / 4171 |
| `1 SUM 00 Adv GTO 000` | 332.9 ms | 398.8 ms | feed 1366 / 1377 |

- **A printed line = 4165 instructions** from `PRT.GO` to ready (the
  printer-interrupt darkness ranking below fits 4164/4165 and nothing else
  in 4160–4191). The 58C List figure is the outlier, likely that session's
  clock ≈1% low.
- **A paper feed = ≈1370 instructions** (fits 1366–1377). Adv issues **two**
  `PRT.FEED`s for one line of paper (`0F50`–`0F56` TI-58C, `0F38`/`0F3B`
  TI-59; a KR counter checks "two lines done?"). The Adv loop's other half
  (second feed → first feed) is ROM-bound: 3348 instructions TI-59, 3534
  TI-58C. One Adv pass on the TI-58C: one click per pass, noisy ≈225 ms then
  quieter ≈175 ms.
- The strokes take 7 × 508 ≈ 3556 of a line's 4165 instructions; the rest
  fits the paper advance to the next line.
- Superseded: the old "197.5 ms for a line and a feed" (from a stopwatch on
  40 ADV lines in 7.9 s). Held ADV is 2 × 1366 ≈ 193 ms per line.

## Dot timing inside a line

Found with the **printer interrupt** (a `PRT.GO` while a line prints cuts the
line short; the 1F keycode via `Op 05`, see Calc-U's
`products/calc-u-59/rom/printerinterrupt.md`).

- A dot row is fired **column by column, right to left**, all 20 characters
  in step. **Column c (5 = rightmost) of row r (from 0) starts
  r·508 + 18 + (5 − c)·64 instructions after `PRT.GO`**: a row's five columns
  take 320 of its 508 instructions.
- TI-58C sweep (Calc-U `examples/debug/printer-interrupt-sweep.ti58c`, cuts
  16 instructions apart; first cut at which each column shows, with the last
  cut before it where it doesn't):

  | Row (from 1) | Col 5 | 4 | 3 | 2 | 1 |
  |---|---|---|---|---|---|
  | 5 | 2049 → 2065 | 2113 → 2129 | 2161 → 2193 | 2241 → 2257 | 2305 → 2337 |
  | 6 | | 2625 → 2641 | 2689 → 2705 | | |

  Rows 1–4 were complete at 1905 and later. Row 5 allows an offset 18–33,
  row 6 22–37.
- TI-59 (`examples/debug/printer-interrupt-bits.ti59`): ten lines that differ
  only in the 1-bits of three character codes. Op 05 takes longer for codes
  with more bits, which moves its `PRT.GO` against the digit counter, and the
  1F path ends in a `WAIT D0` (`05A9`) that waits 0–15 cycles. With L = 4165
  the cuts are 1034, 1035, 1034, 1046, 1045, 1044, 1042, 1040, 1036, 1035.
  All ten show column 5 of row 3, none strongly (best ≈30% of a normal dot).
  Darkness, robust over two runs: line 4 > {5–8} > {1, 2, 3, 9, 10} — the
  order of the cut times. Requires an offset ≤ 18.
- `examples/historic/printer-quirks.ti59` (TI-59, cuts at 1036–1049): barely
  visible specks on most rows with a candidate dot; the "speck positions"
  turned out to be dead col-5 head elements.
- Darkness against heating time before the cut: 0–4 instructions may or may
  not show, ≈12 ≈30%, 15–19 weak to dark, ≈20–30+ a normal dot. Repeats with
  the same cut came out once weaker, once darker: near the threshold the paper
  and the head decide.
- The TI-59 ROM's `Int` of 10^-k is constant (every line cut at 1642), so the
  TI-58C sweep program does not sweep on a TI-59; `INV Int` of 10^k varies
  there (1884–2380).
- Earlier spot observations: printer-interrupt variants `Op 05 X 1F` on the
  TI-58C cut 0.39 into a row (tan) → 3 right columns, 0.53 (CLR) → 4 right
  columns, leftmost weak. A cut ≈1030–1049 after `PRT.GO` prints 2 rows on
  both models.

## The own PC-100A's print head

Test line 2026-10-25: 8 lines of 20 × code 76 `Π`. Element = character 1–20
from the left, dot column 1–5 from the left.

- **Dead:** chars 7, 9, 12, 13 cols 4+5; chars 16, 18 col 5 (their col 4
  almost dead: 2/56, 5/56).
- **Flaky:** char 2 col 2 (24/56), col 3 (2/8); char 9 col 2 (53/56); char 10
  cols 2, 3, 5 (54/56, 7/8, 6/8); char 11 cols 1, 3, 4, 5 (5/8, 1/8, 55/56,
  7/8); char 20 col 4 (52/56).
- The other 77 elements print every time.

Check this map before calling a missing dot a timing effect. Scan geometry at
≈600 dpi: dot pitch ≈9.8–10.0 px, character step ≈6.6–6.74 dots (PC-100A;
6.53 on the PC-100C font); a grid fit must pin x0 to the left margin, since
identical characters let it lock one character off. The user can print only
5–10 test lines before the paper needs readjusting.
