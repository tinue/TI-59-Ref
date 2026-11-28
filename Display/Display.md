# LED Display

Summary: How the 12-digit LED display is multiplexed in IDLE, which nibbles of A and B make each glyph, leading-zero suppression, the C indicator, and the A×B decode table.
Scope: TI-59, TI-58, TI-58C
Sources: SM-5859 pp.9-10, SLADKY-HW p.4, HW:2026 (photos and films of the own TI-59), EMU (Calc-U-59)
Status: draft

## Multiplexing

The display is a 12-position multiplexed 7-segment LED array with decimal points [S:SM-5859 p.9]. Only in IDLE does the
CPU drive it: each instruction strobes one position, the one the digit counter is about to reach, 13 → 2. Register `A`
gives the digit, register `B` the control nibble (digit, minus, degree, double quote, apostrophe, blank); the decimal
point of the position that `R5` names is driven too. Nothing is driven in RUN mode, so the display goes dark while the
calculator computes. A position is strobed one instruction in 16.

On the board, segment lines come straight from the CPU; the digit-common lines go through a digit-driver stage
([../Machines/Service-Manual-Facts.md](../Machines/Service-Manual-Facts.md)).

## Leading-zero suppression

Observed on photos of a real TI-59: while suppression is active and the digit is 0, control nibbles 2 and 4 stay dark
and nibble 5 shows a minus instead of the degree sign; a leftmost 0 stays dark with any nibble. Normal displays use
neither.

## The C indicator

The "C" in the leftmost position is driven by the main processor, the other segments of that position by the ROM chip
(pin 21 carries a combined A+D+E+F segment for it [S:SM-5859 p.10]). In RUN mode its brightness is the number of set
`fA` bits (the flags go out serially); in IDLE it is `fA` bit 14 [S:SLADKY-HW]. The bit count in RUN mode comes from a
film of a real TI-59 running `Pgm 01 SBR =`. A weak C and a lit minus can show in the leftmost position at the same
time.

## Brightness

The error-blink digits of a real TI-59 get a bit dimmer from left to right, without visible flicker. Afterglow and
the duty cycle of the multiplex: [LED-Afterglow.md](LED-Afterglow.md).

## A × B decode table

*Carried over from the earlier analysis, from Sladký's table [S:SLADKY-HW p.4]; not re-checked.* `A` = digit nibble,
`B` = control nibble of the same position.

| B | A=0 | A=1–9 | A=A | A=B | A=C | A=D | A=E | A=F |
|---|-----|-------|-----|-----|-----|-----|-----|-----|
| 0 | blank | digit | A | b | blank | blank | blank | blank |
| 1 | blank | digit | A | b | blank | blank | blank | blank |
| 2 | `"` | `"` | A | `*` (8 without the top) | `"` | `"` | `"` | `"` |
| 3 | blank | `'` | A | b | `'` | `'` | `'` | `'` |
| 4 | blank | `'` | A | b | `'` | `'` | `'` | `'` |
| 5 | `-` | `°` | A | 8 | `°` | `°` | `°` | `°` |
| 6 | `-` | `-` | A | b | `-` | `-` | `-` | `-` |
| 7 | blank | blank | A | b | blank | blank | blank | blank |
| 8 | `0` | digit | A | b | blank | blank | blank | blank |
| 9 | `0` | digit | A | b | blank | blank | blank | blank |

B = 9 overrides suppression: such a position shows `0` where suppression would blank it.

## Shifting the strobe

The CPU's digit and the display strobe share the one digit counter. A program that moves `SET IDLE` out of phase on
purpose shows other positions on real hardware (the assembly example `Decoder.asm` of Calc-U-59).
