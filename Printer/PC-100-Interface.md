# PC-100 Printer Interface

Summary: The connector and bus, the printer opcodes the ROM uses, how a line is built and printed, buttons and TRACE, and the character set.
Scope: TI-59, TI-58, TI-58C
Sources: SM-5859 pp.15-22, US4153937, US3909626, DM-PC100, EMU (Calc-U-59)
Status: cited

The PC-100A and PC-100C printer cradles connect to the calculator through a 14-contact connector and power it through
two large contacts (the battery pack is removed) [S:SM-5859 p.15]. They work on the calculator's own bus: PHI1/PHI2,
IDLE (which syncs the 16 state times S0–S15 of an instruction cycle) and IRG/EXT ([../Machines/Service-Manual-Facts.md](../Machines/Service-Manual-Facts.md)).
PHI1 is on the connector, and the printer's timing is counted from it: [PC-100-Timing.md](PC-100-Timing.md).

## Detection, buttons, TRACE

The printer ties **KP to D0** (TI-59/58); the TI-58C reads it at D10. PRINT and ADV are ordinary keys at row 12 (KP and
KN), the TRACE switch latches KP at digit 15. Details and their effect on timing:
[../Keyboard/Keyboard-Matrix.md](../Keyboard/Keyboard-Matrix.md#peripheral-signals-in-the-matrix).

## Opcodes

| Opcode | Effect |
|---|---|
| `PRT.CLR` | Clear the 20-character buffer |
| `PRT.OUT` | Store one character (6-bit code from `KR[9:4]`) |
| `PRT.FUNC` | Store a 3-character function mnemonic (one of the printer's built-in strings) |
| `PRT.STEP` | Store a blank |
| `PRT.GO` | Print the line; BUSY for 4165 instruction cycles |
| `PRT.FEED` | Half a line of paper; BUSY for ≈1370 cycles |

The buffer is filled right to left; `PRT.GO` prints it left to right. Adv (key, button or program step) issues two
`PRT.FEED`s for one line of paper. The ROM does not wait after a print: it carries on and polls `TST.BUSY` right before
its next print operation, so ROM work overlaps the printer's cycle.

A `PRT.GO` while a line is printing cuts that line short — the **printer interrupt** (during a feed it prints
normally): [Printer-Interrupt.md](Printer-Interrupt.md); the dot timing it exposes: [PC-100-Timing.md](PC-100-Timing.md).

## Character set

64 printable characters (6-bit codes) and 40 built-in 3-character strings (SIN, COS, TAN, LNX, STO, RCL, …); the
code page is US 4,153,937 Table VII [S:US4153937]. Up to 20 characters per line on 2.5-inch thermal paper, 5 × 7 dots
per character.
