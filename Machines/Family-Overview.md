# TI-58, TI-58C and TI-59: the Family

Summary: The three models, their chips, ROM images, RAM sizes, peripherals and the differences between them.
Scope: TI-59, TI-58, TI-58C
Sources: TI59-ROM (dumps and README), DM-TMC0580, DM-TMC0560, DM-TMC0540, SLADKY-HW, EMU (Calc-U-59)
Status: emulator-verified

The TI-58 (1977), TI-59 (1977) and TI-58C (1979) are programmable calculators built from TI's TMS0500 chip family:
one CPU (TMC0501), ROM chips that also hold constants and scratch registers, RAM chips, and peripherals on the same
serial bus. The TI-58 and TI-59 run the **same ROM**; the TI-58C has a revised ROM with constant memory.

## Models at a glance

| | TI-59 | TI-58 | TI-58C |
|---|---|---|---|
| ROM chips | TMC0582 + TMC0583 + TMC0571B | same as TI-59 | CD2400 + CD2401 + TMC0573 |
| Clock | 455 kHz resonator (TP0240-family chip) | 384 kHz resonator | DSCOM RC oscillator, ≈394 kHz base, varies per unit |
| Instructions/s (running) | 14,219 | 12,000 | ≈12,300 |
| Idle (display) mode | ÷ 4 | ÷ 4 | full speed |
| User RAM | 120 registers (960 steps), 4 × TMC0598 | 60 registers (480 steps), 2 × TMC0598 | 60 registers + 4 raw cells (E000–E003): 1 K × 4 CMOS SRAM behind a TMC0591 |
| RAM access opcodes | `RAM.OP` | `RAM.OP` | `MEMWR` / `MEMRD` |
| Default partition | 479.59 | 239.29 | 239.29 |
| Card reader | yes (TMC0594; card switch at digit 10) | no (D7–KR veto, digit 10 open) | no |
| Printer-present line | KP at digit 0 | KP at digit 0 | KP at digit 10 |
| Constant memory | no | no | yes (RAM kept while switched off) |
| Solid State Software module | yes (TMC0540 CROM) | yes | yes |
| Step dispatch / module fetch (ROM) | `0837` / `082F` | same | `082B` / `0823` |

Every chip ID of the family, markings and revisions: [TMS0500-Chips.md](TMS0500-Chips.md); pinouts:
[TMS0500-Pinouts.md](TMS0500-Pinouts.md). Clock details: [Clocks.md](Clocks.md). Timing measured on real units: [../Measurements/](../Measurements/README.md).

## ROM image

Every model's ROM is 6,144 × 13-bit words, `0000`–`17FF`, from three chips: two DSCOM-type chips of 2,560 words
(which also hold a 32-row constant ROM each) and one 1,024-word BROM.

| Range | TI-59 / TI-58 | TI-58C |
|---|---|---|
| `0000`–`09FF` | TMC0582 | CD2400 |
| `0A00`–`13FF` | TMC0583 | CD2401 |
| `1400`–`17FF` | TMC0571B | TMC0573 (8-pin BROM) |

All three ranges hold executable code. The CPU sends the address serially on EXT every cycle; the top three bits are
the chip select, mask-programmed per chip, and only the matching chip drives IRG [S:DM-TMC0580]. The dumps were read by
the Datamath Calculator Museum in 2023 (TI-59-ROM, `dumps/`); the recorder plays the CPU, so a chip read alone answers
only its own range. On the TI-58C the CD2400 sits piggyback on the CD2401 with all pins in parallel; if the pair was
read in place, the two names could be swapped — the image is right by address either way.

Map of the address space, RAM and the constant ROM: [../Memory/Memory-Map.md](../Memory/Memory-Map.md).

## How the ROM tells the models apart

The hardware has no model identifier.

- **TI-59 vs TI-58: RAM size.** The reset routine writes register 90 and reads it back
  [ROM:TI-59-ROM/disasm/TI59-commented.asm@0377]. On the 60-register TI-58 the write is out of range and reads back
  0; the compare at `0390` and the branch at `0393` select the 60-register layout. The reset traces of the two models
  differ only there.
- **TI-58 card logic.** The TI-58 runs the card code too; with no reader its digit-10 line is open and a D7–KR
  connection vetoes the card wait ([../Keyboard/Keyboard-Matrix.md](../Keyboard/Keyboard-Matrix.md)).
- **TI-58C**: its own ROM; no card code path, printer line on digit 10.

## RAM size and the TI-58C's extra cells

RAM layout, the partition (Op 17) and the four raw cells E000–E003 of the TI-58C:
[../Memory/Memory-Map.md](../Memory/Memory-Map.md). The TI-58C's memory partition quirk:
[../Memory/TI-58C-Partition-Quirk.md](../Memory/TI-58C-Partition-Quirk.md).

## Peripherals

| Peripheral | Chip | Document |
|---|---|---|
| Magnetic card reader (TI-59 only) | TMC0594 | [../Card-Reader/](../Card-Reader/README.md) |
| PC-100A / PC-100C printer cradle | TMC0251 (TMC0250-type printer chip); the PC-100, PC-100A and PC-100B also carry the TMC0561 and TMC0569 BROMs for the SR-52 and SR-56, unused by the TI-59 and removed in the PC-100C [S:DM-TMC0250] [S:DM-TMC0594] | [../Printer/](../Printer/README.md) |
| Solid State Software module | TMC0540 CROM | [../Modules/Solid-State-Modules.md](../Modules/Solid-State-Modules.md) |
