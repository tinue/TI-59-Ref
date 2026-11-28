# Solid State Software Modules (TMC0540 CROM)

Summary: The module chip's commands, the module image layout, how the ROM executes module programs, and the PRG SOURCE flag.
Scope: TI-59, TI-58, TI-58C
Sources: DM-TMC0540, SLADKY-HW, ROM:TI-59-ROM/disasm/TI59-commented.asm@082F, EMU (Calc-U-59)
Status: emulator-verified

A module is a TMC0540-type CROM: 5,000 × 8-bit keycode memory with its **own address counter**, read serially over EXT
[S:DM-TMC0540]. The 14 TI modules (Master Library TMC0541 to RPN Simulator TMC0555) are dumped in TI-59-ROM
(`dumps/modules/`, `modules/*.rom.yaml`).

## Commands (control class `0xA`, low nibble `0xE`)

| Mnemonic | Datamath name | Effect |
|---|---|---|
| `LIB.IN` | FETCH | EXT = data[addr] << 4, then addr + 1; wraps at 5000 |
| `LIB.HI` | FETCH HIGH | High nibble of the current byte; no advance |
| `LIB.PC` | LOAD PC | addr = addr/10 + KR[7:4]·1000; four calls load a 4-digit BCD address, LSD first |
| `LIB.PC.IN` | UNLOAD PC | One BCD digit of addr per call (positions 0–3); no change |

The read position restarts when the ROM switches between LOAD PC and UNLOAD PC. An address of 5000 or more reads 0.
Every FETCH is preceded by a FETCH HIGH of the same byte. An empty slot reads EXT = 0.

## Image layout

```
0000          number of programs N (BCD)
0001          copy protection (00 = copyable, 01 = protected)
0002+2(n−1)   2-byte BCD start address of program n
…             2-byte BCD pointer one past the last keycode of program N
…             keycodes (one 2-digit BCD keycode per byte)
… 4999        filler keycode 92 (INV SBR)
```

Labels repeat across programs; the label search scans from the program start, byte by byte, and never leaves the
program. Labels are never cached: a taken label branch (`Dsz`, `GTO` label) re-reads the header and re-scans from the
program start on every pass.

## Where the ROM talks to the module

| ROM address (TI-59/58) | Purpose |
|---|---|
| `1377` / `137C` | Header reads (program table) |
| `1390` / `1394` | Label search |
| `082B` (`LIB.HI`) / `082F` (`LIB.IN`) | Execution fetch; on the TI-58C `081F` / `0823` |
| `1370`, `1389`, `12B4` | LOAD PC (header / search start / execution start) |

All execution fetches, operand bytes included, come from the execution site. The flag registers cannot tell execution
fetches from search fetches (checked by trace); only the fetch address can.

## PRG SOURCE (SCOM[0] nibble 3)

Where the running program's steps come from. The run loop (`07C9`), the display formatter (`0553`), the key epilogue
(`06BD`) and the SBR launch (`0A57`) ask only "non-zero?"; the step fetch tests bit 0 (`08B7`, module) and then bit 3
(`0B98`, keycode table).

| Value | Meaning |
|---|---|
| 0 | Keyboard / RAM program |
| 1 | Module program; the CROM counter is live |
| 2, inside a RTN back into a module program | RTN writes the popped level into SCOM[0] (`1192`); the return path reloads the CROM PC with `LIB.PC` ×4 and sets the flag back to 1 at `1506`, 16 instructions later |
| 2, 4, 6 elsewhere | **Fast mode**: a RAM program on the sub-program path, reachable only through firmware bugs (`TI-59-ROM/disasm/fastmode.md`) |
| 3, 5, 7, 9 | Undocumented; act like 1 (bit 0 is tested first) |
| 8 (and A, C, E) | Keycode sub-program in the constant ROM (Σ+, x̄/σ, Op 11–15, P→R/R→P, D.MS); the SCOM[0] step counter (000–383) is used |

Source 2 exists because a module caller cannot be pushed as source 1: header and search traffic clobber the CROM
counter, so the saved address has to be restored from the return level before fetching resumes.

The program currently selected (`Pgm nn`) is kept in SCOM[9] nibbles 4–3; the current one in 6–5.
