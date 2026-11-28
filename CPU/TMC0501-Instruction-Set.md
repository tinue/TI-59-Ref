# TMC0501 Instruction Set

Summary: Every instruction class bit by bit: branch, flag operations, keyboard scan, wait/control and peripheral commands, ALU; and the ROM's common code idioms.
Scope: TI-59, TI-58, TI-58C
Sources: US4153937, SLADKY-HW, ti-5x reference emulator
Status: draft

*Carried over from the first analysis of the ROM (2026, kept in the private TI-59-Material) and not re-checked against the current listings. Where it disagrees with [TMC0501-Registers.md](TMC0501-Registers.md), the other document wins; known conflicts are in [../Open-Questions.md](../Open-Questions.md).*

Register-level summary and the two-cycle memory operations: [TMC0501-Registers.md](TMC0501-Registers.md). The mnemonics are those of the TI-59-ROM listings.

## Instruction set

All instructions are **13 bits** wide. Bit 12 distinguishes branches from
everything else. The next three bits (11:8) distinguish the remaining classes.

### Opcode Map

```
Bit 12  Bits 11:8  Class
──────  ─────────  ─────────────────────────────────────────
  1       any       Branch
  0       0x0       Flag operations
  0       0x8       Keyboard scan
  0       0xA       Wait / Control
  0       other     ALU
```

---

### Branch

Bit 12 = 1.

```
13-bit opcode:  1 C OOOOOOOO D
                │ │ ││││││││ │
                │ │ └────────┴── offset (10 bits, bits 10:1)
                │ └──────────── condition: 1=JC, 0=JNC
                └────────────── branch marker (always 1)
                                D (bit 0): direction: 0=forward, 1=backward
```

**Mnemonics:**

| Mnemonic | Condition | Taken when |
|----------|-----------|------------|
| `JNC target` | bit 11 = 0 | COND = 0 (Jump if No Carry) |
| `JC target` | bit 11 = 1 | COND = 1 (Jump if Carry) |

**Target address:**
```
offset = (opcode >> 1) & 0x3FF
target = PC - offset    if bit 0 = 1  (backward)
target = PC + offset    if bit 0 = 0  (forward)
```
PC is already pointing at the next instruction when the branch evaluates, so
`JNC self` would be an infinite loop, and the offset 0 is not used as a branch
(opcode 0x1000 = `JNC` with offset 0 = fall-through, effectively a NOP).

**Special case — clear COND:**

Opcode `0x1002` (and `0x1802`): `JNC +1` with the direction bit set such that
the target equals the next sequential address. Since `JNC` is taken only when
COND=0, and the target is the fall-through address anyway, this instruction
always falls through — but as a side effect of decoding, the firmware uses it
as the standard idiom to **unconditionally clear COND**. The disassembler
annotates it with `; clear COND`.

```asm
1002  JNC 0007  ; clear COND  ← COND is cleared regardless of branch taken/not
```

---

### Flag Operations

Bits 12:8 = `0_0000` (hi nibble of opcode = 0x0).

```
13-bit opcode:  0 0000 bbbb ssss
                        ││││ ││││
                        │└┴┴─┘└┴┴── sub-operation (bits 3:0)
                        └────────── bit index (bits 7:4)
```

**Sub-operations (bits 3:0):**

| Code | Mnemonic | C equivalent | Sets COND? |
|------|----------|--------------|------------|
| 0x0  | `TST fA[b]`              | if (fA & (1<<b)) COND=0 | Yes |
| 0x1  | `SET fA[b]`              | fA \|= (1<<b)           | No  |
| 0x2  | `CLR fA[b]`              | fA &= ~(1<<b)           | No  |
| 0x3  | `TOG fA[b]`              | fA ^= (1<<b)            | No  |
| 0x4  | `SWAP fA[b],fB[b]`      | swap fA[b] and fB[b]    | No  |
| 0x5  | `SET KR[b]`              | KR \|= (1<<b)           | No  |
| 0x6  | `MOV fA[b],fB[b]`       | fA[b] = fB[b]  (B→A)   | No  |
| 0x7  | `MOV fA[1..4],R5`       | fA = (fA & ~0x1E) \| (R5<<1) | No |
| 0x8  | `TST fB[b]`              | if (fB & (1<<b)) COND=0 | Yes |
| 0x9  | `SET fB[b]`              | fB \|= (1<<b)           | No  |
| 0xA  | `CLR fB[b]`              | fB &= ~(1<<b)           | No  |
| 0xB  | `TOG fB[b]`              | fB ^= (1<<b)            | No  |
| 0xC  | `CMP fA[b],fB[b]`       | if (fA[b]==fB[b]) COND=0 | Yes |
| 0xD  | `CLR KR[b]`              | KR &= ~(1<<b)           | No  |
| 0xE  | `MOV fB[b],fA[b]`       | fB[b] = fA[b]  (A→B)   | No  |
| 0xF  | `MOV fB[1..4],R5`       | fB = (fB & ~0x1E) \| (R5<<1) | No |

**Note on COND for `TST`/`CMP`:** These instructions clear COND when the
condition **is true**. COND is not explicitly set to 1 by these instructions —
it remains whatever it was before, or was restored by the post-branch reset.
In practice, before any `TST`, either COND has been restored to 1 (after a
branch sequence) or was set to 1 by an earlier explicit restore.

**Special opcode `0x0015`:** `MOV fA[1..4],R5` (bit=1, subop=5). In the context
of FUNC_CALL_PREG, this writes the 4-bit function code from R5 into fA[1..4].
The disassembler annotates this as `; PREG` when it appears at 0x0015.

---

### Keyboard Scan

Bits 12:8 = `0_1000` (hi nibble = 0x8).

```
13-bit opcode:  0 1000 cccc Mccc
                       ││││ │└┴┴── column bits 2:0
                       ││││ └───── mode bit (0=scan-all, 1=test-row)
                       └┴┴┴────── column bits 6:3 (shifted up by 1 in opcode)
```

**Mnemonic:** `KEY xx` (where xx is the 8-bit opcode byte shown in hex)

The 7-bit key mask is reconstructed from the opcode as:
```
col_mask = (opcode & 0x07) | ((opcode >> 1) & 0x78)
col_mask ^= 0x7F   (active-low: 0 = matching column pressed)
```

**Mode bit (opcode bit 3):**
- **0 — scan all rows**: the instruction is re-executed (using `FLG_HOLD`) on
  every digit clock until digit 0 completes, giving the CPU a full scan of all
  16 keyboard rows. If a matching key is found, KR is updated with the row/column
  result and COND is cleared.
- **1 — test current row**: tests only the row corresponding to the current digit
  counter value. COND is cleared if any matching key in that row is active.

The most common usage is `KEY FBh` (scan all rows, waiting for any key) at
`KEY_SCAN_IDLE`, which idles the CPU until a keypress is detected.

---

### Wait / Control

Bits 12:8 = `0_1010` (hi nibble = 0xA).

```
13-bit opcode:  0 1010 aaaa llll
                       ││││ └┴┴┴── sub-operation (lo nibble, bits 3:0)
                       └┴┴┴────── argument (bits 7:4)
```

**Sub-operations (lo nibble = bits 3:0):**

| lo | Mnemonic | Effect |
|----|----------|--------|
| 0x0 | `WAIT Dn` | Hold CPU until digit counter == arg (n = bits 7:4). Used for timing synchronization with the keyboard scan or display. |
| 0x1 | `CLR.IDLE` | Clear the IDLE flag. CPU exits idle / low-power mode. |
| 0x2 | `CLR fA` | Clear all 16 bits of fA at once. |
| 0x3 | `WAIT.BUSY` | Wait for BUSY signal (behavior not fully documented; marked N.C. in emulator). |
| 0x4 | `INC KR` | KR += 0x0010 (increments bits 7:4 by 1). If bits 15:4 all become zero, bit 0 is toggled. Used to step through SCOM constant table. |
| 0x5 | `TST KR[a]` | If KR bit `a` is set, COND = 0. |
| 0x6 | `MOV R5,fA[1..4]` / `MOV R5,fB[1..4]` / `MEMWR` / `MEMRD` | Copy flag bits 4:1 to R5. Bit 4 of opcode selects fA (0) or fB (1). On TI-58C: opcodes 0x0A76→`MEMWR`, 0x0A86→`MEMRD`. |
| 0x7 | `MOV R5,#a` | R5 = arg (immediate 4-bit value). |
| 0x8 | *(printer/card — see table below)* | Peripheral I/O operations. |
| 0x9 | `SET.IDLE` | Set IDLE flag. CPU enters idle/low-power state; emulator skips cycles faster. |
| 0xA | `CLR fB` | Clear all 16 bits of fB at once. |
| 0xB | `TST.BUSY` | COND = 0 if printer or card reader busy signal is asserted. |
| 0xC | `MOV KR,EXT[4..15]` | Copy EXT register bits 15:4 into KR bits 15:4, preserving KR bits 3:0. Used when loading KR from a card/library read. |
| 0xD | `SWAP KR,SR` | Swap KR and SR atomically. The primary "save return address" instruction. |
| 0xE | *(library/NOP — see table below)* | Library module operations. |
| 0xF | `STOF` or `RCLF` | Bit 4 of opcode: 0 = STOF, 1 = RCLF. Triggers SCOM register store/recall using the current IO/Sout[0] as address. |

**Printer/Card sub-operations (lo = 0x8, arg = bits 7:4):**

| arg | Mnemonic | Effect |
|-----|----------|--------|
| 0x0 | `MOV R5,KR[4..7]` | R5 = KR bits 7:4 |
| 0x1 | `MOV KR[4..7],R5` | KR bits 7:4 = R5 |
| 0x2 | `CRD.IN` | Read card nibble → EXT |
| 0x3 | `CRD.OUT` | Write KR[7:4] → card buffer |
| 0x4 | `CRD.OFF` | End card op; flush write or advance read address |
| 0x5 | `CRD.RD` | Begin card read |
| 0x6 | `PRT.OUT` | Send KR[7:4] as 6-bit character to printer buffer |
| 0x7 | `PRT.FUNC` | Send KR[7:4] as 7-bit function code to printer |
| 0x8 | `PRT.CLR` | Clear printer character buffer |
| 0x9 | `PRT.STEP` | Advance printer position (space) |
| 0xA | `PRT.GO` | Print buffer contents, advance paper |
| 0xB | `PRT.FEED` | Paper feed (line advance) |
| 0xC | `CRD.WR` | Begin card write |
| 0xD | *(unknown)* | Unknown / no-op |
| 0xE | *(unknown)* | Possibly sets COND |
| 0xF | `RAM.OP` | Flag next IO as RAM operation specifier |

**Library sub-operations (lo = 0xE, arg = bits 7:4):**

| arg | Mnemonic | Effect |
|-----|----------|--------|
| 0x0 | `LIB.IN` | Fetch one byte from library module → EXT |
| 0x1 | `LIB.PC` | Load library PC from KR[7:4] (tens digit) |
| 0x2 | `LIB.PC.IN` | Read current library PC ones digit → EXT |
| 0x3 | `LIB.HI` | Fetch high nibble of library byte → EXT (without advancing pointer) |
| 0x4–0xF | *(NOP)* | No-operation |

---

### ALU

All instructions with bit 12 = 0 and hi nibble ∉ {0x0, 0x8, 0xA}.

```
13-bit opcode:  0 ffff ooooo ddd
                  ││││ │││││ └┴┴── destination register (bits 2:0)
                  ││││ └┴┴┴┴───── ALU operation (bits 7:3)
                  └┴┴┴──────────── field mask (bits 11:8)
```

**Destination register (bits 2:0):**

| Code | Name | Notes |
|------|------|-------|
| 0 | `A` | Primary accumulator |
| 1 | `IO` | ALU output bus (also sets FLG_IO_VALID for pending STO/RCL) |
| 2 | `AxB` | Exchange A and B (when opcode bits 7:4 = 0xD) |
| 3 | `B` | Secondary accumulator |
| 4 | `C` | Working register |
| 5 | `CxD` | Exchange C and D (when opcode bits 7:4 = 0xD) |
| 6 | `D` | Working register |
| 7 | `AxE` | Exchange A and E (when opcode bits 7:4 = 0xD) |

Destination codes 2, 5, 7 are **exchange** operations. The field mask still
applies: only the digits within the mask are swapped.

**ALU operations (bits 7:3, 5-bit index):**

| Index | Mnemonic | Operation |
|-------|----------|-----------|
| 0x00 | `ADD dst.fld, A, #N` | dst = A + N (N from field mask constant) |
| 0x01 | `SUB dst.fld, A, #N` | dst = -(A + N) (BCD negate-and-add) |
| 0x02 | `MOV dst.fld, B` | dst = B |
| 0x03 | `NEG dst.fld, B` | dst = -B |
| 0x04 | `ADD dst.fld, C, #N` | dst = C + N |
| 0x05 | `SUB dst.fld, C, #N` | dst = -(C + N) |
| 0x06 | `MOV dst.fld, D` | dst = D |
| 0x07 | `NEG dst.fld, D` | dst = -D |
| 0x08 | `SHL dst.fld, A` | dst = A shifted left within field |
| 0x09 | `SHR dst.fld, A` | dst = A shifted right within field |
| 0x0A | `SHL dst.fld, B` | dst = B shifted left |
| 0x0B | `SHR dst.fld, B` | dst = B shifted right |
| 0x0C | `SHL dst.fld, C` | dst = C shifted left |
| 0x0D | `SHR dst.fld, C` | dst = C shifted right |
| 0x0E | `SHL dst.fld, D` | dst = D shifted left |
| 0x0F | `SHR dst.fld, D` | dst = D shifted right |
| 0x10 | `ADD dst.fld, A, B` | dst = A + B |
| 0x11 | `SUB dst.fld, A, B` | dst = A - B |
| 0x12 | `ADD dst.fld, C, B` | dst = C + B |
| 0x13 | `SUB dst.fld, C, B` | dst = C - B |
| 0x14 | `ADD dst.fld, C, D` | dst = C + D |
| 0x15 | `SUB dst.fld, C, D` | dst = C - D |
| 0x16 | `ADD dst.fld, A, D` | dst = A + D |
| 0x17 | `SUB dst.fld, A, D` | dst = A - D |
| 0x18 | `ADD dst.fld, A, const` | dst = A + CONSTANT[KR_index] |
| 0x19 | `SUB dst.fld, A, const` | dst = A - CONSTANT[KR_index] |
| 0x1A | `MOV dst.fld, #N` *(; io read)* | dst = 0 (but reads from IO/SCOM/RAM depending on flags) |
| 0x1B | `MOV dst.fld, #-N` | dst = -N (or dst = 0 when N = 0) |
| 0x1C | `ADD dst.fld, C, const` | dst = C + CONSTANT[KR_index] |
| 0x1D | `SUB dst.fld, C, const` | dst = C - CONSTANT[KR_index] |
| 0x1E | `MOV dst.fld, R5` | dst = R5 (broadcasts R5 to every digit in the field) |
| 0x1F | `MOV dst.fld, -R5` | dst = -R5 |

**Notes on special operations:**

- `ADD/SUB … const` (0x18, 0x19, 0x1C, 0x1D): uses the SCOM constant selected
  by KR as the second operand. This is the mechanism for loading math constants
  (ln(2), π, etc.) from the TMC0571 constant ROM.

- `MOV dst.fld, #N ; io read` (0x1A): in context where `FLG_RECALL` is set,
  this reads from `SCOM[REG_ADDR]` into the destination. The label `; io read`
  in the disassembly signals this dual purpose.

- `XCH A.fld,B` / `XCH C.fld,D` / `XCH A.fld,E`: Exchange operations use
  destination codes 2, 5, 7 respectively. The opcode bits 7:4 must be 0xD
  for the exchange variant to trigger; otherwise these codes behave as
  ordinary ALU destinations (rarely used that way in the ROM).

- The `|#N` annotation in the disassembly: when a field's constant N is non-zero
  AND the opcode is not in a "direct mode" (bits 7:4 ∉ {0x0, 0x2, 0xD}), the
  disassembler appends `|#N` to remind the reader that the BCD constant is active
  in this operation.

---

## Common code patterns

### Unconditional branch

```asm
JC target          ; COND is always 1 after a non-branch (auto-restore)
```
Because COND is always restored to 1 after the preceding non-branch instruction,
`JC` at the start of a basic block is effectively unconditional.

### Conditional test + branch

```asm
TST  fA[8]           ; COND = 0 if overflow bit is set
JC OVERFLOW_HANDLER ; taken if COND=1 (overflow NOT set — branch if clear)
JNC OVERFLOW_HANDLER ; taken if COND=0 (overflow IS set — branch if set)
```
Note the sense: `TST` **clears** COND when the bit **is** set (active-low
logic). So `JNC` after `TST` branches when the tested bit is set.

### Clear COND idiom

```asm
JNC next_addr       ; opcode 0x1002 — "clear COND"; always falls through
next_addr: …
```
Used to explicitly clear COND before a sequence that relies on COND=0.

### SCOM store/recall

```asm
ADD  IO.ALL,C,#0     ; IO = C; Sout[0] = C[0] (= register address)
STOF                 ; SCOM[Sout[0]] = (previous IO content)
```

```asm
ADD  IO.ALL,C,#0     ; set up address in Sout[0]
RCLF                 ; prime recall; next ALU const-read delivers SCOM data
MOV  A.MANT,#N       ; ; io read — actually reads SCOM[addr] into A.MANT
```

### Subroutine call via PREG

```asm
MOV  R5,#7           ; function code = 7
MOV  fA[1..4],R5     ; encode into fA[1..4]  (; PREG)
SET  KR[8]           ; dispatch flag
JC FUNC_DISPATCH   ; jump to dispatch table
```

### Subroutine return via SWAP KR,SR

At call site:
```asm
SWAP  KR,SR           ; save current KR (with return address) into SR
JC CALLEE          ; jump to callee
```
At return site:
```asm
SWAP  KR,SR           ; restore KR (= return address from SR)
JC computed_return  ; PREG-based jump back
```

### Idle wait loop (KEY_SCAN_IDLE)

```asm
KEY_SCAN_IDLE:
00A9: 0A10  WAIT D1       ; synchronize to digit 1 timing
00AA: 08FB  KEY FB       ; scan all rows; COND=0 if key pressed
00AB: 18FE  JC next     ; if COND=1 (no key), ...
; ... eventually loops back to KEY_SCAN_IDLE
```

### SCOM constant load (INC KR chain)

```asm
; Select CONSTANT[5]:
JC  CONST_KR_ADV_5    ; jump into the chain at position 5
; Executes: INC KR × 5, then CLR KR[8]
; KR now points to CONSTANT[5] entry
ADD   A.MANT,A,const    ; A += CONSTANT[5] (= some math constant)
```

---
