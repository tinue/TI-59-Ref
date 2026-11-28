# Open Questions

Contradictions, unknowns and missing documents, with a proposed test where one exists. The detail stays in the
document that owns the question; this page is the overview. When a question is settled, fix the owning document and
remove it here.

## Missing documents

| Topic | What is missing | Where the facts are today |
|---|---|---|
| Programming | Synthetic programming (pseudo-keycodes, Ind tricks) | the private translation of Larini's text [S:LARINI-SP]; `TI-59-ROM/disasm/TI59-ROM-Guide.md` § "Pseudo-keycodes" |
| Programming | Fast mode as a technique (the ROM side is in TI-59-ROM) | `TI-59-ROM/disasm/fastmode.md` |
| Memory | Firmware use of every SCOM row and flag bit | `TI-59-ROM/disasm/TI59-ROM-Guide.md` § "SCOM register map", § "Flags" |
| Printer | PC-100A vs PC-100C differences (none expected; all printer timing was measured on a PC-100A; both use the TMC0251, the PC-100C without the SR-52/56 BROMs) | |

## Conflicts between sources

| Question | Detail | Test |
|---|---|---|
| "Clear COND" | [CPU/TMC0501-Instruction-Set.md](CPU/TMC0501-Instruction-Set.md) (carried over) says `JNC +1` (`1002`) clears COND to 0; [CPU/TMC0501-Registers.md](CPU/TMC0501-Registers.md) says "clear COND" in the listings means restore it to 1. | Trace `1002` in the emulator; check the instruction against US 4,153,937. |
| `RAM.OP` op 2 | Sladký: "clear 1 RAM register"; the ROM and a real TI-59 test suggest it clears the whole RAM ([CPU/TMC0501-Registers.md](CPU/TMC0501-Registers.md#two-cycle-memory-operations)). | Run the reset routine's `RAM.OP` op 2 with another address on a real unit (e.g. via a fast-mode program). |
| TI-58C clock source | Datamath: TI-58/58C/59 bond D0 to DSCOM pin 14, oscillator off. Measured on a TI-58C: pin 14 is the oscillator node, no D0, no clock chip ([Machines/Clocks.md](Machines/Clocks.md)). Reported to the museum's curator, who agreed to correct the pages (2026-11-28). | Remove this row once the Datamath pages are corrected; a second TI-58C would confirm the board. |
| TP0335 package | Datamath shows the TP0240 family as 8-pin; the own TI-59's TP0335 has its PHI outputs on pins 4 and 10 | Photograph and count the pins. |
| Card bank format | [Card-Reader/Card-Reader.md](Card-Reader/Card-Reader.md) carries Sladký's table over; not checked against the ROM's card routines. | Compare with `TI-59-ROM/disasm/TI59-ROM-Guide.md` § "Magnetic cards". |

## Unknowns on the hardware

| Question | Where | Proposed test |
|---|---|---|
| Which die of the TI-58C's CD2400/CD2401 stack wires CLK to pin 14; which parts set the rate; what moves it between sessions | [Machines/Clocks.md](Machines/Clocks.md) | Continuity of the 82 pF cap and nearby R to pin 14; PHI1 against temperature and supply. |
| A `PREG` jump to address 0 | [CPU/TMC0501-Registers.md](CPU/TMC0501-Registers.md#computed-jump-preg) | The emulator ignores it; a ROM path that computes 0 would show it on hardware. |
| The TI-59's per-row cut timing of the printer interrupt is off by a few cycles for some rows in the emulator | [Printer/PC-100-Timing.md](Printer/PC-100-Timing.md) | Trace the lines whose cut falls near a column start. |
| Card write timing (byte period; does it follow the clock?) and the lead-in from grab to first data | [Card-Reader/Card-Read-Timing.md](Card-Reader/Card-Read-Timing.md) | Record a Write pass; logic analyser on EXT/IRG/IDLE during a read. |
| TI-58 error blink lit phase ≈0.03 s shorter in the model than filmed | [Measurements/Timing-Measurements.md](Measurements/Timing-Measurements.md) | A direct-view TI-58 video (10 × Pause). |
| Azimuth of the TI-59's card head against the cards' writer | [Card-Reader/Card-Recovery.md](Card-Reader/Card-Recovery.md) | Cross-track alignment on captured waveforms. |
