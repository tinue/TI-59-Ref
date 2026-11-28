# The TMC0501 processor

Registers, instruction set, ALU, and the bus between the CPU and the ROM/SCOM chips.

- What does `KR` hold after a key scan? What is PREG? → `TMC0501-Registers.md`
- How is a branch opcode encoded? → `TMC0501-Instruction-Set.md`
- Which digits does `.MANT` select? → `TMC0501-ALU.md`
- What does EXT carry in each state time? Where are the SCOM registers? → `TMS0500-Bus.md`

`TMC0501-Instruction-Set.md`, `TMC0501-ALU.md` and `CPU-SCOM-Interconnect.md` are carried over from the first analysis (draft); `TMC0501-Registers.md` wins where they differ.

## Documents

<!-- files:begin -->
| File | Model | Status | KB | What it answers |
|---|---|---|---|---|
| [CPU-SCOM-Interconnect.md](CPU-SCOM-Interconnect.md) | all | draft | 15 | How the CPU and the ROM/SCOM chips stay in step through IDLE: RUN and IDLE modes, state times, the display and keyboard phases. |
| [TMC0501-ALU.md](TMC0501-ALU.md) | all | draft | 6 | Which digits each field mask selects, the constant injected by #N, how shifts and BCD correction work, and why the IO bus carries uncorrected digits. |
| [TMC0501-Instruction-Set.md](TMC0501-Instruction-Set.md) | all | draft | 15 | Every instruction class bit by bit: branch, flag operations, keyboard scan, wait/control and peripheral commands, ALU; and the ROM's common code idioms. |
| [TMC0501-Registers.md](TMC0501-Registers.md) | all | emulator-verified | 6 | The CPU's registers (A–E, KR, SR, fA/fB, EXT, PREG, IO, R5), the number layout, COND, the computed jump and the two-cycle SCOM/RAM operations. |
| [TMS0500-Bus.md](TMS0500-Bus.md) | all | cited | 6 | How the TMC0501E talks to the ROM, RAM, module, card and printer chips: state and digit times, what EXT carries in each state time, constant and register access over the I/O bus, and the scan lines. |
<!-- files:end -->
