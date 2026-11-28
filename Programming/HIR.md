# HIR Operations (Op 82)

Summary: What the HIR operations are, how they reach the pending arithmetic registers, and what they are used for.
Scope: TI-59, TI-58, TI-58C
Sources: DISPLAY-NL, 52NOTES (V2N9, V2N10), PPC-NOTES
Status: cited

Heinrich Schnepf (376), publisher of the German PPC newsletter *DISPLAY*, discovered that `p82` can be used to access the pending arithmetic registers. TI acknowledged awareness of this capability, but did not explain why it had not been announced.

A PC-100A listing gives `p82` the mnemonic `HIR`, interpreted as *Hierarchy Internal Register*. In this note:

- `HIR mn` refers to an operation.
- `HIR n` refers to HIR register number `n`.

For `n = 1..8`, the operation digit `m` behaves as:

- `m = 0`: `STO`
- `m = 1`: `RCL`
- `m = 3`: `SUM`
- `m = 4`: `PRD`
- `m = 5`: `INV SUM`
- `m=6,7,8 or 9`: `INV Prd`

Observed HIR usage:

- Nested arithmetic pushes operands to HIR 1, then 2, 3, ... 8.
- Print buffering maps `Op 1..4` to HIR `5..8`.
- `INV P/R` uses the first two available HIRs, plus 7 and 8.
- `P/R` uses the first available HIR, plus 7 and 8.
- `D.MS` and `INV D.MS` use the first two available HIRs.
- `sigma+` and `sigma-` use HIR 7 and 8.
- `x-bar` uses the first available HIR.
- `Op 11` uses first two available.
- `Op 12` and `Op 15` use first three available.
- `Op 13` uses first four available.
- `Op 14` uses first three available plus HIR 8.

Unlike SR-52 registers 60-69, HIRs do not appear to reformat pushed operands or attach operators to them. Nested arithmetic operands therefore remain "clean" and can be recalled intact (`HIR 1n`). Stacked operands can be changed (`HIR 0n`) or modified (`HIR mn` where `m = 3,4,5,9`) before operator execution.

No fractured-digit behavior was observed. `CLR`, `CMS`, and `CP` do not clear HIRs.

The only observed clearing method (aside from explicitly storing zeros) is powering off via `0 0`, which clears only HIR 5 through 8, and only when the 58/59 is connected to the printer. Without printer connection, `Op 0..5` execute as `INT`.

HIR 5-8 reformat print code and do not perform normal register arithmetic on print-code data produced by `Op 1..4`. However, synthesized print code can be placed in HIR 5-8 to enable normal register arithmetic on those values. This allows direct modification of print buffers without using ordinary registers.

The printer appears to act on the 10 LSDs of the 13-digit mantissa of a print-buffer HIR, analogous to SR-52 fractured-digit techniques.

To synthesize print code, fill the 3 MSDs with non-zero digits, then append the desired 10 print-code digits.

Example (print `ABCDE` in the leftmost print sector):

1. Key `99913141 EE 5` and store with `HIR 05`.
2. Key `51617`, then `SUM` with `HIR 35`.
3. Key `Op 5` to print `ABCDE`.

To change `C` to `*`:

1. Key `3.6 EE 5`.
2. `SUM` with `HIR 35`.
3. Key `Op 5` and get `AB*DE`.

Starting with `1314151617 Op 1` does not allow `HIR 35` register summing to work. Register arithmetic in HIRs appears to work only for integer, integer-fraction, or floating-point operands.

User access to HIRs likely has many practical and esoteric applications. In a teaching application, Heinrich zeroes HIR 1 before halting for student input; after input, HIR 1 is tested for zero as a cheating indicator.

In a biorhythm program, he uses HIR 2-8 to store intermediate results, freeing data registers for print code. That program also plots multiple points and uses CROM program ML-20 for calendar calculations.

Partitioning detail from the original note:

- Effective partition: `463.61`
- During program entry: `479.59`
- To pre-store final two print constants: `399.69`

The original listing introduced symbol conventions:

- `#` for `2nd` dropped
- `L = LBL`
- `S = STO`
- `R = RCL`
- `* = IND`
- `rtn = INV SBR`
- Synthesized numeric groups shown in quotes, e.g. `DSZ "56" 1 "82"`

`p82` is written as `HIR` (and must be synthesized). Leading zeros are omitted when address codes are followed by non-numeric tokens.

Robert Snow (212) appears to have reached the same discovery independently (reported Sep 1, 1977). A question from A. B. Winston (707) highlighted a way for running programs to detect whether a 58/59 is connected to the printer, since `Op 1` writes printer-formatted display into HIR 5 only when printer-connected.

The sequence (as reported):

`0 HIR 05 7 Op 1 HIR 15 CP x=t`

This is suggested as a way to make programs operate both with and without a printer, which could improve many CROM programs.

## More on HIR Operations (58/59)

R. G. Snow (212) notes that `Op 1..4` copy the display into the 10 LSDs of HIR 5-8. This is a non-normalized data format.

When such a value is displayed or used in register arithmetic, it is normalized: the digit string shifts left until the mantissa's most significant digit is non-zero, while corresponding decapower decrements compensate.

In normalized form, original print code is not directly interpreted correctly, but adding a 1-digit integer can restore correct print interpretation.

Example:

- `1314151617 Op 1 Op 5` prints `ABCDE`.
- `1 HIR 35` normalizes HIR 5 in a way that still prints `ABCDE` with `Op 5`.
- `1.5 EE 7 HIR 55` effectively erases `C`; subsequent `Op 5` produces `AB DE`.

Snow points out that because the printer only inspects mantissa digits, multiplications/divisions by powers of ten on normalized content do not change printer interpretation.

He also suggests using `P/R` to transfer `X` and `T` register contents into HIR 7 and 8:

`a x<>t b P/R`

This stores `a` in HIR 7 and `b` in HIR 8.

He further reports that an `SST` over a `HIR`, followed by manually keyed `IND ab`, performs the HIR operation specified by ordinary register `ab`.
