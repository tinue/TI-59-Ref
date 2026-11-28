# TMC0501 Registers and Data Paths

Summary: The CPU's registers (A–E, KR, SR, fA/fB, EXT, PREG, IO, R5), the number layout, COND, the computed jump and the two-cycle SCOM/RAM operations.
Scope: TI-59, TI-58, TI-58C
Sources: US3900722, US4153937, SLADKY-HW, ROM:TI-59-ROM/disasm/TI59-ROM-Guide.md, EMU (Calc-U-59)
Status: emulator-verified

The TMC0501 is a 4-bit, digit-serial BCD processor: every register is 16 nibbles, and an instruction passes all 16
digits through the ALU in one instruction cycle (16 digit times). A field mask selects which digits are written. The
instruction formats are in [TMC0501-Instruction-Set.md](TMC0501-Instruction-Set.md); digit-level ALU behaviour in
[TMC0501-ALU.md](TMC0501-ALU.md).

## Data registers (16 × 4 bit)

| Register | Purpose |
|---|---|
| `A` | Accumulator; `A[2..13]` drives the 12 display digits |
| `B` | Accumulator; `B[2..13]` holds the display-control nibbles |
| `C`, `D` | Working registers |
| `E` | Only reachable through `A<>E` exchanges |

Number layout: nibble 0 = flags (bit 1 mantissa sign, bit 2 exponent sign), nibbles 1–2 = exponent, nibbles 3–15 =
mantissa (most significant digit in 15). The firmware's number formats: `TI-59-ROM/disasm/TI59-ROM-Guide.md`
§ "Number formats".

## Control and address registers

| Register | Width | Purpose |
|---|---|---|
| `KR` | 16 bit | Key register: scan result, jump target (bits 15–4), constant-row index, PREG trigger (bit 1) |
| `SR` | 16 bit | Return-address parking; `SWAP KR,SR` is the ROM's call/return mechanism (there is no stack and no CALL) |
| `fA`, `fB` | 16 bit | Flag registers; their meanings: `TI-59-ROM/disasm/TI59-ROM-Guide.md` § "Flags" |
| `EXT` | 16 bit | External data latch (card reader, module); valid one cycle after `CRD.IN` / `LIB.*` |
| `PREG` | 13 bit | Computed-jump latch |
| IO (`Sout`) | 16 × 4 bit | ALU output on the IO bus; carries SCOM and RAM addresses and data |
| `R5` | 4 bit | Scratch nibble: the result digit at the field's constant position after every ALU op, `MOV R5,#n`, decimal-point position |
| digit counter | 4 bit | 15 → 0 → 15, one step per instruction; drives the display multiplex and the keyboard row strobe |
| PC | 13 bit | Program counter, `0000`–`1FFF` (the ROM ends at `17FF`) |

## COND

COND is **active-low**. It rests at 1; a satisfied test (`TST`, `KEY`, an ALU carry out of the field) drives it to 0.
So `JC` (condition bit 1) is taken when COND is at rest and `JNC` when a test hit: `TST fB[x]; JNC handler` reads "if
`fB[x]` is set, branch". After a branch, the next non-branch instruction restores COND to 1, so in a run of branches only
the first sees the test result. "Clear COND" in the listings means *restore it to 1*.

## Computed jump (PREG)

```
1. SET KR[1]   at the end of this step: PREG := KR[15:4] | KR[0] << 12, KR[1] cleared
2. next instruction (delay slot) executes, then PC := PREG, PREG := 0
```

HOLD outranks PREG: a held instruction keeps the redirect pending. A branch in the delay slot defers it to the next
non-branch instruction. `PREG = 0` counts as "no jump" in the emulator (open on real hardware:
[../Open-Questions.md](../Open-Questions.md)).

## SCOM registers

16 rows × 16 nibbles of scratch registers, eight in each DSCOM chip ([TMS0500-Bus.md](TMS0500-Bus.md#scom-data-registers)), not
user-accessible, cleared at reset. The firmware's use
of every row: `TI-59-ROM/disasm/TI59-ROM-Guide.md` § "SCOM register map". Two rows with a fixed hardware-visible role:

- **SCOM[9]** — module and partition bookkeeping: nibble 15 list-data flag; 6–5 current module program; 4–3 pending
  `Pgm nn`; 2 card/memory protection; 1 number of RAM chips (TI-58C: high nibble of E000's address); 0 program-partition
  registers ÷ 10 (Op 17).
- **SCOM[14]/[15]** — the 6-level subroutine return stack: SCOM[15] levels 1–3, SCOM[14] levels 4–6, SCOM[15]
  nibble 0 the depth (F = empty). Each level is 5 nibbles: the caller's PRG SOURCE flag, then a 4-digit BCD position
  LSD first (RAM register · 10 + byte, or the CROM address). The 7th level is dropped silently.

These follow Sladký's SCOM table [S:SLADKY-HW], trace-verified (`TI-59-ROM/traces/sbr444-quirk-analysis.md`).

## Two-cycle memory operations

The first instruction latches an address and sets a pending operation; the next ALU instruction moves the data
through IO. If that instruction does not drive IO, the bus reads 0 and 0 is written.

| Operation | Cycle 1 | Cycle 2 (and 3) |
|---|---|---|
| SCOM store/recall | `STOF` / `RCLF`: row := IO[0] | ALU: store IO → SCOM[row], or recall SCOM[row] as operand |
| RAM, TI-59/58 (`RAM.OP` `0AF8`) | `RAM.OP` | ALU: op := IO[0] (0 read, 1 write, 2 clear all, 4 clear 10), address := IO[3]·10 + IO[2] (IO[3] may be hex: registers 100–119); next ALU: the data |
| RAM, TI-58C (`MEMWR` `0A76`, `MEMRD` `0A86`) | address := IO[1]·16 + IO[0] (binary) | ALU: write IO into RAM within this instruction's field, or read as operand |

**`RAM.OP` op 2 clears the whole RAM, whatever the address** (inference): the ROM issues it only in the reset routine
(`0385`, address 90), and a real TI-59 lost all program steps and registers and kept t when a program reached that code
by a fast-mode entry. Sladký's table calls op 2 "clear 1 RAM register"; that table is itself reverse-engineered.

## Constant ROM

64 rows × 16 nibbles, 32 in each DSCOM chip (the `*-CONST-K` dumps). Rows 0–15 are the numeric constants of the
transcendental functions; rows 16–63 hold the 384 keycodes of the keycode sub-programs (Σ+, x̄/σ, Op 11–15, P→R/R→P,
D.MS). An ALU constant operand reads the row selected by KR bits 4–6 and 8–11; the ROM walks it with `INC KR`.
Listing: `TI-59-ROM/disasm/TI59-keycode-programs.asm`.
