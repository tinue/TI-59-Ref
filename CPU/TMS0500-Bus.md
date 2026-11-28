# TMS0500 Bus: IDLE, EXT, IRG, I/O, BUSY

Summary: How the TMC0501E talks to the ROM, RAM, module, card and printer chips: state and digit times, what EXT carries in each state time, constant and register access over the I/O bus, and the scan lines.
Scope: TI-59, TI-58, TI-58C
Sources: DM-TMS0500, DM-TMC0580, DM-TMC0540, DM-TMC0560, DM-TMC0250, SM-5859 pp.15-22
Status: cited

## Timing

Two non-overlapping clocks PHI1 and PHI2 (up to 250 kHz by design, 225–230 kHz in the TI-58/59 chips' specs). One
**state time** is PHI1 → pause → PHI2 → pause, one bit operated on in every chip. Sixteen state times S0–S15 make one
**digit time** = one instruction cycle. State times count up; **digit times count down** D15 → D0, which makes leading
zero suppression easier.

The TMC0501E's **IDLE** output synchronizes all other chips: its negative edge marks S0. Its positive edge can come at
any state time S1–S15; the position tells "calculating" from "idle – display". Some designs use IDLE to slow the clock
in display mode (the TP0240 does, ÷ 4) [S:DM-TMC0580].

## Signals

| Signal | Direction | Carries |
|---|---|---|
| IDLE | ARITH → all | S0 sync; calculating vs display |
| PHI1, PHI2 | clock → all | state times |
| EXT | ARITH → ROMs (and CROM ↔) | the ROM address and control bits, serially; CROM data back; 2-digit BCD keycodes from the CROM |
| IRG | ROMs → ARITH (and → peripherals) | the 13-bit instruction word, serially; peripherals listen to decode their commands |
| I/O 1, 2, 4, 8 | bidirectional | one digit per state time: constants, SCOM registers, RAM data, addresses |
| D0–D15 | DSCOM → keyboard, display | digit times, descending; keyboard rows and LED digit commons |
| KN–KT | keyboard → ARITH | the 7 key inputs |
| BUSY | printer → ARITH | via KR |

## What EXT carries (ROM addressing)

In every instruction cycle the TMC0501E sends on EXT [S:DM-TMC0580]:

| State time | Bit |
|---|---|
| S0 | PREG: load the address counter (computed jump) |
| S1 | COND: condition for a conditional branch |
| S2 | HOLD: suppress the auto-increment of the address counter |
| S3–S12 | lower 10 bits of the ROM address, LSB first |
| S13–S15 | upper 3 bits = chip select CS0–CS7, MSB last |

So every ROM chip keeps its own address counter and "listens" to the instruction to compute the next address; only the
chip whose mask-programmed CS matches drives IRG. At power-on the TMC0501E sends a 1 at S0 and 0 after it for a few
digit times, loading 0x000 into the CS0 chip. HOLD is how slow peripherals stall the CPU: the same instruction is
repeated (the card reader uses it, [../Card-Reader/Card-Read-Timing.md](../Card-Reader/Card-Read-Timing.md)).

## Constants over the I/O bus

A "recall constant" instruction makes the SCOM/DSCOM chips put a 16-digit constant on the I/O bus, one digit per state
time, within one instruction. EXT selects it:

| State time | Bit |
|---|---|
| S0 | always 0 (constant ROM, not a jump) |
| S3–S5 | constant address bits 0–2, LSB first |
| S7 | address bit 4 |
| S8–S10 | upper 3 bits = chip select, MSB last |

Up to 128 constants are addressable; a DSCOM holds 32. All TMS0500 scientific calculators share the same first 16:

| Addr | Value | Constant |
|---|---|---|
| 00 | 2.302585092994 | ln 10 |
| 01 | 0.69314718055995 | ln 2 |
| 02 | 0.095310179804325 | ln 1.1 |
| 03 | 0.0099503308531681 | ln 1.01 |
| 04 | 0.00099950033308342 | ln 1.001 |
| 05 | 0.000099995000333297 | ln 1.0001 |
| 06 | 0.0000099999500003988 | ln 1.00001 |
| 07 | 0.00000099999949991807 | ln 1.000001 |
| 08 | 0.78539816339745 | arctan 1 |
| 09 | 0.099668652491162 | arctan 0.1 |
| 0A | 0.0099996666866652 | arctan 0.01 |
| 0B | 0.00099999966666687 | arctan 0.001 |
| 0C | 0.000099999999666667 | arctan 0.0001 |
| 0D | 1.57079632679486 | π / 2 |
| 0E | 3.141592653589793238 | π |
| 0F | 5.729577951308 | 18 / π (degrees per radian ÷ 10) |

On the TI-58/58C/59 the second half of the first DSCOM's constants and all of the second DSCOM's hold keycodes: the
keycode sub-programs (Σ+, x̄, P→R, D.MS, Op 11–15). That is 48 rows × 16 digits = 384 keycodes. Listing:
`TI-59-ROM/disasm/TI59-keycode-programs.asm`.

## SCOM data registers

The DSCOM adds **eight 16-digit registers** to the five (A–E) of the TMC0501E, as serial-access memories; the older
SCOMs had two (F and G). They are reached like the constants: the DSCOM listens for "store F" / "recall F" on IRG and
moves the value over the I/O bus. "Store/recall G" is not supported by the DSCOM. With two DSCOMs the TI-58/59 has the
**16 SCOM registers**: eight implement the AOS (pending operations), the rest housekeeping [S:DM-TMC0580]. Their use:
[TMC0501-Registers.md](TMC0501-Registers.md#scom-registers).

## Keyboard and display scanning

The DSCOM outputs the 16 digit times on D0–D15; the TMC0501E reads the keyboard on KN–KT and drives the segments SA–SH
and DP. Diodes in the matrix identify the configuration [S:DM-TMC0580]:

| Diode / switch | Means |
|---|---|
| D7–KR | TI-58 |
| D10–KR (card sense switch) | TI-59 card present |
| D0–KP | PC-100 printer attached |
| PRT, ADV, TRC nodes on the cradle | PRINT, PAPER ADVANCE, TRACE |
| BUSY of the printer chip on KR | active during all 16 digit times |

How the ROM samples them: [../Keyboard/Keyboard-Matrix.md](../Keyboard/Keyboard-Matrix.md).

## The module (CROM) on the bus

The TMC0540 uses the same EXT and IRG pins as a BROM but reverses the directions: it listens on IRG for its four
commands (LOAD PC, FETCH, FETCH HIGH, UNLOAD PC) and either listens or talks on EXT (half duplex). Patents call it the
"second ROM", the instruction ROMs the "first ROM" [S:DM-TMC0540].

## The printer chip on the bus

The TMC0250-type printer chip takes the instruction on IRG (one pin in TMS0500 mode), the 6-bit character code
serially on EXT, and answers with BUSY; IDLE and PHI sync it like any other chip [S:DM-TMC0250]. Printer side:
[../Printer/PC-100-Interface.md](../Printer/PC-100-Interface.md).
