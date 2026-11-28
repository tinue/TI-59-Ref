# Keyboard Matrix, Scan Instructions and Peripheral Lines

Summary: How the digit counter scans the keyboard, which instructions sample the K lines, the KR result format, and which peripheral signals (card switch, printer) sit in the matrix.
Scope: TI-59, TI-58, TI-58C
Sources: SM-5859 pp.7-8, SLADKY-HW, ROM:TI-59-ROM/disasm/TI59-commented.asm@062A, HW:2026-10-20 (own TI-59), EMU (Calc-U-59)
Status: emulator-verified

## The matrix

The free-running digit counter is the only scanner: it drives the display multiplex and the keyboard row strobe at
once. Keyboard rows sit at digits 1–9 (D1–D9). The 7 sense lines KN, KO, KP, KQ, KR, KS, KT are read in parallel.
Instructions only sample the row being strobed, or stall until a chosen row comes up. The keyboard itself is passive
(metal domes between a D line and a K line); its connector pinout: [../Machines/Service-Manual-Facts.md](../Machines/Service-Manual-Facts.md).

## Instructions that attend to the scan lines

| Mnemonic | Cycles | What it does |
|---|---|---|
| `KEY […] ALL` | HOLDs | Re-executes every cycle, riding the counter down. Stops on a masked-in K line active at the current row (COND cleared, `KR` loaded) or at digit 0, the last row it samples (no key, COND stays 1). |
| `KEY […]` | 1 | Samples the current row against the mask; clears COND on a hit. **Never writes `KR`.** |
| `TST.BUSY` | 1 | Clears COND if KR (bit 4) is active at the current row **or** the printer is busy. |
| `WAIT Dn` | HOLDs | Stalls until the counter equals *n*; releases at once if it already does. Reads no K lines; it makes the *next* instruction run at a known row. |
| `WAIT.BUSY` | 1 | Undocumented. |

The bracket list in a `KEY` mnemonic is the K-line mask. The idle scan `KEY [N,O,P,Q,S,T] ALL` leaves out KR, which
carries peripheral signals.

**`WAIT` off by one:** the counter decrements before each instruction, so the instruction after `WAIT Dn` runs at digit
**n−1**. `WAIT D11` + `TST.BUSY` samples digit 10; `WAIT D1` + `KEY [P]` samples digit 0.

**`KR` after a scan-all hit:**

```
KR = (digit << 4) | (K-line index << 8)
      bits 7:4 = row (1–9)     bits 10:8 = line (0 = KN … 6 = KT)
```

No hit leaves `KR` unchanged. Two masked-in lines active in the same row discard the hit (multi-key rejection).

| Goal | ROM idiom |
|---|---|
| Scan the keyboard | `WAIT D14` + `KEY […] ALL`: start at the top, ride down to row 1 |
| Probe one signal | `WAIT Dn+1` + `KEY […]` or `TST.BUSY`: park until the row is strobed, sample once |

## Debounce

A new key is first seen at the **arming** scan (`0657`) and re-sampled at the **confirmation** scan (`065A`) one full
16-digit sweep later; only a key down at both is accepted at `0661` (`CLR.IDLE`). After that the row and column are in
KR and the matrix no longer matters. A key still held after processing parks the loop in the release gates
(`0627`–`0633`); it cannot re-trigger.

## Peripheral signals in the matrix

| Digit | Line | Signal | How the ROM samples it |
|---|---|---|---|
| 10 (TI-59) | KR | Card switch (active = no card); open on the TI-58 | `WAIT D11` + `TST.BUSY` in the idle loop (`063E`); invisible to the scan |
| 7 (TI-58/58C) | KR | Card veto: a D7–KR connection, absent on the TI-59 [S:SLADKY-HW]. With digit 10 open, every TI-58 idle pass goes through the second card poll (`0459`) and returns. The TI-58C ROM never probes digit 7 | `WAIT D8` + `TST.BUSY` at `0459`, reached only from the idle loop's `JC 0459` (`0640`) |
| 0 (TI-59/58) | KP | Printer connected (the PC-100 ties KP to D0) | `WAIT D1` + `KEY [P]`; the idle scan sees it too, as a row-0 key that it discards |
| 10 (TI-58C) | KP | Printer connected (the TI-58C has no D0: [../Machines/Clocks.md](../Machines/Clocks.md)) | `WAIT D11` + `KEY [P]` |
| 12 | KP | Printer PRINT button | ordinary scan hit at row 12 |
| 12 | KN | Printer ADV button | ordinary scan hit at row 12 |
| 15 | KP | Printer TRACE switch (latching) | above the scan window; polled in the keystroke/print path |

Confirmed on the own TI-59: a card inserted while it sits idle starts the motor and is read without a key press (idle
loop → `0459` → `045D` read → `053F`).

## The printer line in the idle scan

Because `KEY […] ALL` samples digit 0, on a TI-59 or TI-58 with a printer the arming scan stops at "row 0" on every idle
pass, the confirmation scan finds it again, and the row guard (`065C`–`0660`) discards it: two extra digit sweeps per
pass. The steady idle pass is 9.0 ms stand-alone and 18.0 ms with a printer (TI-59). This doubles the error-blink
period on the printer (0.899 s against 0.449 s). The TI-58C moved the line to D10; its idle loop sends rows 10 and 11 to
`0A25`, which rescans below the line, and adds a blink-counter step there. Measurements:
[../Measurements/Timing-Measurements.md](../Measurements/Timing-Measurements.md).
