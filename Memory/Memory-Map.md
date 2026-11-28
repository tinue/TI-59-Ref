# Memory Map: ROM, RAM, Constant ROM, SCOM

Summary: Where the ROM, the user RAM (program steps and data registers), the partition, the TI-58C's raw cells E000–E003 and the constant ROM live.
Scope: TI-59, TI-58, TI-58C
Sources: TI59-ROM, DM-TMC0580, SLADKY-HW, ROM:TI-59-ROM/disasm/TI59-ROM-Guide.md, EMU (Calc-U-59)
Status: emulator-verified

## ROM

6,144 × 13-bit words, `0000`–`17FF`, from three chips (two 2,560-word DSCOMs and a 1,024-word BROM); all executable
code. Chips per model and the chip select: [../Machines/Family-Overview.md](../Machines/Family-Overview.md#rom-image).
Addresses `1800`–`1FFF` are not populated.

## User RAM

| Model | Registers | RAM chips | Top (BCD, SCOM[13] nibbles 5–3) | Default partition |
|---|---|---|---|---|
| TI-59 | 120 × 16 nibbles | 4 × TMC0598 (240 × 8 bits each) | 119 | 479.59 |
| TI-58 | 60 | 2 × TMC0598 (240 × 8 bits each) | 59 | 239.29 |
| TI-58C | 60 + raw cells 60–63 | 1 K × 4 CMOS SRAM (RCA, then TC5047AP or µPD445L) behind a TMC0591 | 59 | 239.29 |

- **Steps and registers share the cells from opposite ends.** Program steps fill registers from the bottom (2 nibbles
  per step, units digit first, 8 steps per register); data registers count down from the top, Rnn = RAM[top − nn].
- **The partition** (SCOM[9] nibble 0 = program registers ÷ 10) is set by Op 17. **Op 17 erases nothing**: moving the
  boundary only changes how a cell is read, and moving it back restores the old contents.
- **STO/RCL reach only 00–99.** On the TI-59 the lowest 20 registers (RAM[0..19]) can only ever be program steps.
- **Autodetection:** the reset routine writes register 90 and reads it back; the TI-58 reads 0 and takes the
  60-register layout ([../Machines/Family-Overview.md](../Machines/Family-Overview.md#how-the-rom-tells-the-models-apart)).

## TI-58C raw cells E000–E003

The TI-58C has **60 addressable registers, like the TI-58**, plus 4 raw RAM cells (RAM[60]–RAM[63]) outside that space.
They are read and written only by `MEMWR`/`MEMRD`, which address raw RAM 0–63, and they keep their contents with the
rest of the constant memory. With the TI-58C's own partitions they are out of reach of `STO`/`RCL` (top = 59); a
partition hacked like a TI-59's (TI PPC Notes V5N7) sets top = 119, and they become R59–R56.

RAM[60] (E000) is the firmware's system register (signature, partition, Fix):
`TI-59-ROM/disasm/TI58C-ROM-Guide.md` § "E000: the system register". A partition quirk of the TI-58C:
[TI-58C-Partition-Quirk.md](TI-58C-Partition-Quirk.md).

## Constant ROM

64 rows × 16 nibbles, 32 in each DSCOM: numeric constants (rows 0–15) and the keycode sub-programs (rows 16–63, 384
keycodes). Details: [../CPU/TMC0501-Registers.md](../CPU/TMC0501-Registers.md#constant-rom).

## SCOM registers

16 rows × 16 nibbles: eight registers in each of the two DSCOM chips (TMC0582/0583, CD2400/CD2401), moved over the
I/O bus [S:DM-TMC0580]. Use: [../CPU/TMC0501-Registers.md](../CPU/TMC0501-Registers.md#scom-registers); access:
[../CPU/TMS0500-Bus.md](../CPU/TMS0500-Bus.md#scom-data-registers).

## Module memory

A Solid State Software module is a separate 5,000 × 8-bit memory with its own address counter:
[../Modules/Solid-State-Modules.md](../Modules/Solid-State-Modules.md).
