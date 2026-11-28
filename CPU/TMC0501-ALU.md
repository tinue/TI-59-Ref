# TMC0501 ALU: Digit Layout, Field Masks, Digit-Serial Execution

Summary: Which digits each field mask selects, the constant injected by #N, how shifts and BCD correction work, and why the IO bus carries uncorrected digits.
Scope: TI-59, TI-58, TI-58C
Sources: US4153937, SLADKY-HW, ti-5x reference emulator
Status: draft

*Carried over from the first analysis of the ROM (2026, kept in the private TI-59-Material) and not re-checked against the current listings. Where it disagrees with [TMC0501-Registers.md](TMC0501-Registers.md), the other document wins; known conflicts are in [../Open-Questions.md](../Open-Questions.md).*

## Register Digit Layout

Each 16-digit BCD register encodes a floating-point number in the following layout.
Digit 0 is the first digit output by the serial ALU (least significant position):

```
 Digit index:  15  14  13  12  11  10   9   8   7   6   5   4   3   2   1   0
               ──────────────────────────────────────────── ─────────── ───
  Field name:  ◄──────────────── MANT (13 digits) ────────────────────► EXP  DPT
               MMSD                                                 LLSD/MLSD

  MANT: digits 3–15 (most significant digit = digit 15 = MMSD)
  EXP:  digits 1–2  (2-digit BCD exponent)
  DPT:  digit  0    (decimal point / special flag)
  ALL:  digits 0–15 (entire register)
  MAEX: digits 1–15 (mantissa + exponent, excluding digit 0)
  MMSD: digit  15   (mantissa most significant digit, via cpos=15)
  MLSD: digits 3–15 with carry constant at digit 3 (MLSD with #5) or digit 3 (#1)
  LLSD: digit  3    alone (boundary digit between EXP and MANT)
```

The floating-point encoding (from patent documentation and emulator source):
- **D[0]**: decimal point position within the mantissa (0 = rightmost)
- **D[1]–D[2]**: two-digit BCD exponent; the sign convention may use tens-complement
- **D[3]–D[15]**: 13-digit BCD mantissa, D[15] = most significant digit

This layout means that `ADD C.DPT,C,#1` increments the decimal point counter,
`SUB C.DPT,C,#1` decrements it, and `ADD C.EXP,C,#0` operates only on the
two exponent digits.

---

## Field Masks

When the disassembler writes `ADD A.MANT,C,#0`, the `.MANT` field specifier
limits which digits of the destination are updated. From the reference emulator:

| Mask name | Digits (start–end) | Constant position | Constant value |
|-----------|-------------------|-------------------|----------------|
| `ALL`     | 0–15 (all)        | digit 0           | 0              |
| `DPT`     | 0–0               | digit 0           | 0              |
| `DPT` (#1)| 0–0               | digit 0           | 1              |
| `DPT` (#xC)| 0–0              | digit 0           | 0xC            |
| `LLSD`    | 3–3               | digit 3           | 1              |
| `EXP`     | 1–2               | digit 1           | 0              |
| `EXP` (#1)| 1–2               | digit 1           | 1              |
| `MANT`    | 3–15              | digit 3           | 0              |
| `MLSD`    | 3–15              | digit 3           | 5              |
| `MLSD` (#1)| 3–15             | digit 3           | 1              |
| `MAEX`    | 1–15              | digit 1           | 0              |
| `MAEX` (#1)| 1–15             | digit 1           | 1              |
| `MMSD`    | 1–15              | digit 15          | 1              |

The constant value (`cval`) is injected at the constant position (`cpos`) during
the ALU operation — effectively a BCD immediate added to the field. This is what
`#N` means in the disassembly:

```asm
ADD C.DPT,C,#1       ; C[0] = C[0] + 1  (BCD, only digit 0)
SUB C.DPT,C,#1       ; C[0] = C[0] - 1
MOV A.ALL,#-0        ; A[0..15] = 0 (negated zero = zero in BCD)
```

---

## Digit-Serial Execution

The ALU does not operate on the full 64-bit register at once. It loops through
all 16 digits from D[0] to D[15] in a single instruction cycle, propagating a
BCD carry between digits. The field mask gates which positions update the
destination register. The digit at `mask.start` always writes to `R5` as a
side effect.

Shift operations (`SHL`, `SHR`) shift within the masked field:
- `SHL dst.fld, src` — left-shift: SHL **goes through the ALU** before the
  shift is applied. This means BCD correction runs for D[1]–D[15], but D[0]
  (DPT) is **not BCD-corrected** — if DPT holds a value > 9, `SHL.ALL` will
  inject it uncorrected into D[1] (EXP LSB). Effectively shifts digits toward
  higher indices (toward MSD).
- `SHR dst.fld, src` — right-shift: SHR does **not** go through the ALU. It
  is a pure digit shift toward lower indices (toward LSD). ALU still runs to
  update R5 and optionally drive IO, but the result is not BCD-corrected.

BCD arithmetic carries propagate automatically: if the BCD sum of two digits
exceeds 9, carry propagates to the next digit. At the end of the field, any
remaining carry **clears COND** (rather than overflowing into the next field).

### IO Bus and Pre-BCD Data

**Critical emulation detail:** The IO bus is driven directly from the ALU
output **before** BCD correction is applied. This means:
- The IO bus can carry hexadecimal (non-BCD) digits on any position.
- All 16 digits are always processed by the ALU regardless of the field mask —
  the mask only controls which digits are written back to the destination
  register.
- When the IO bus value is later read back into a register (e.g. via `MOV
  dst,#N ; io read`), BCD correction is then applied, which can cause
  apparently wrong results if the IO bus held non-BCD digits.

Example from HW manual: `9999999F + 00000001` produces `00000000` in the
register but the IO bus carries `AAAAAAA0`; reading that back applies BCD
correction → `11111100`.

---
