# Error Blink Loop

Summary: How the ROM blinks the display after an error on the TI-59 and TI-58C: the IDLE and RUN phases, the inner idle loop, and the differences between the two ROMs.
Scope: TI-59, TI-58C
Sources: traces of the early emulator (2026)
Status: draft

*Carried over from the first analysis of the ROM (2026, kept in the private TI-59-Material) and not re-checked against the current listings. Where it disagrees with the annotated listings in TI-59-ROM, the other document wins; known conflicts are in [../Open-Questions.md](../Open-Questions.md).*

Measured blink periods and why the printer changes them: [../Measurements/Timing-Measurements.md](../Measurements/Timing-Measurements.md).

## Error blink loop

### Overview

The error blink during error conditions (e.g., division by zero) is produced by a **continuous loop that toggles the IDLE flag**, creating alternating visible and blank display phases. The display is **only visible in IDLE mode** (IDLE=1); when IDLE=0 (RUN mode), the LED segments are blanked.

The loop is **not a separate error handler** but rather a keyboard-scanning idle loop with an integrated computation phase that maintains the blink. Execution traces show ~5–6 complete blink cycles (13 IDLE transitions total) across ~4.2 MB of trace data.

---

### TI-58C Loop Structure

**Location:** 0x062C–0x0652 (continuous loop with conditional branch to computation phase)

#### Phase 1: IDLE Loop (Display Visible)

```
0x062C: 0A09  SET.IDLE         ← IDLE = 1 (display visible)
0x062D: 0AF0  WAIT D15
0x062E: 0824  KEY 24
062F: 1011  JNC 0627
0630: 0AD0  WAIT D13
0631: 08FB  KEY FB
0632: 1017  JNC 0627
0633: 0AA0  WAIT D10
0634: 08F3  KEY F3
0635: 180A  JC 063A
0636: 0A75  TST KR[7]
0637: 1821  JC 0627
0638: 0A65  TST KR[6]
0639: 1825  JC 0627
063A: 00B0  TST fA[11]
063B: 00B3  TOG fA[11]
063C: 181F  JC 062D          ← Loop back to 0x062D (stay in IDLE)
063D: 0098  TST fB[9]
063E: 1818  JC 064A          ← Jump to inner idle loop at 0x064A
```

**Behavior:** Keyboard scanning with WAIT synchronizations. The test at 0x063A/0x063B toggles a flag; if the condition branches, loop back to 0x062D (stay visible). Otherwise, fall through to 0x063F.

#### Phase 2: RUN Phase (Display Blank)

```
063F: 0A01  CLR.IDLE         ← IDLE = 0 (display blank)
0640: 0CD5  C<>D MX
0641: 0F24  C=C+1 MX
0642: 0921  IO=C+0 MANT
0643: 0A18  MOV KR[4..7],R5  ← Error display encoded
0644: 0CD5  C<>D MX
0645: 0A45  TST KR[4]
0646: 1008  JNC 064A
0647: 0213  B=B DP
0648: 0A10  WAIT D1
0649: 0A09  SET.IDLE
064A: 0A00  WAIT D0
... [inner keyboard scan loop] ...
0650: 0AD0  WAIT D13
0651: 0820  KEY 20
0652: 182B  JC 063D         ← Jump back to test at 0x063D
```

**Behavior:** 
1. CLR.IDLE at 0x063F blanks the display
2. Computation phase: arithmetic operations (C<>D, C+1, register moves)
3. Inner loop at 0x064A: WAIT D0, KEY FE, conditional jumps
4. SET.IDLE at 0x0649 prepares to re-enable display
5. Jump at 0x652 returns to branch test at 0x063D, which re-enables IDLE and displays error

#### Loop Cycle

```
IDLE (visible) → Branch test (0x063D/0x063E) → CLR.IDLE (0x063F) → 
Computation (0x0640–0x0652) → SET.IDLE (0x0649) → WAIT (0x064A) → 
JC 063D → Loop to IDLE test
```

Each cycle produces one visible **blink**: ~800 μs blank (RUN), ~4.2 ms visible (IDLE 4× throttle).

---

### Inner Idle Loop at 0x064A

**Note:** Address 0x064A is **not an entry point** — it is jumped to from 0x063E/0x0646 and from 0x0659 (alternative path). It is part of the keyboard scan idle sequence:

```
064A: 0A00  WAIT D0         ← Synchronize to digit 0
064B: 08FE  KEY FE          ← Scan specific key columns
064C: 1762  JNC 09FD        ← If no match, exit to 0x09FD
064D: 0AB0  WAIT D11
064E: 0A0B  TST.BUSY
064F: 1750  JNC 09F7
0650: 0AD0  WAIT D13
0651: 0820  KEY 20
0652: 182B  JC 063D         ← Jump back to main branch test
```

---

### Trace Validation

Execution traces (CMS.txt) confirm the loop structure:

| Transition | PC | Instruction | IDLE |
|-----------|-----|------------|------|
| 1st visible | 0x062C | SET.IDLE | 1→1 |
| Enter computation | 0x063F | CLR.IDLE | 1→0 |
| Computation phase | 0x0640–0x0652 | Arithmetic, KEY scan | 0 |
| Re-enable display | 0x0649 | SET.IDLE | 0→1 |
| Back to visible | 0x064A–0x0652 | WAIT, KEY, branch | 1 |
| **Repeat** | 0x063D | TST fB[9] | (loop) |

Over ~112k lines of trace, the sequence repeats ~26 IDLE transitions = ~13 on/off cycles, matching the visible blink effect in the calculator output.

---

---

### TI-59 Loop Structure

**Location:** 0x062B–0x0660 (continuous loop with extended keyboard scanning)

#### Phase 1: IDLE Loop (Display Visible)

```
0x062B: 0A09  SET.IDLE         ← IDLE = 1 (display visible)
0x062C: 0AE0  WAIT D14
0x062D: 0820  KEY 20
0x062E: 180C  JC 0634          ← Inner key scan loop
0x062F: 0A45  TST KR[4]
0x0630: 0A55  TST KR[5]
0x0631: 0A65  TST KR[6]
0x0632: 0A75  TST KR[7]
0x0633: 1019  JNC 0627         ← Branch back to 0x0627
0x0634: 0AE0  WAIT D14
0x0635: 0820  KEY 20
0x0636: 180C  JC 063C          ← Jump to main test
0x0637: 0A45  TST KR[4]
0x0638: 0A55  TST KR[5]
0x0639: 0A65  TST KR[6]
0x063A: 0A75  TST KR[7]
0x063B: 1029  JNC 0627         ← Branch back to 0x0627
0x063C: 00C8  TST fB[12]       ← Main branch test (IDLE loop condition)
0x063D: 00A8  TST fB[10]
0x063E: 0AB0  WAIT D11
0x063F: 0A0B  TST.BUSY
0x0640: 1BCF  JC 0459          ← Exit to alternative path if busy
```

**Behavior:** Two rounds of keyboard scanning with WAIT synchronizations. Multiple branch conditions test flag bits to determine whether to stay in IDLE or proceed to computation.

#### Branch Test at 0x0641–0x0642

```
0x0641: 0098  TST fB[9]        ← Test error/display flag
0x0642: 1828  JC 0656          ← If true (fB[9] set), jump to inner IDLE loop
                                 ← If false, fall through to RUN phase
```

**Logic:** If fB[9] is **set** (active-low: condition true means fB[9] is 0), branch to 0x0656 (inner IDLE loop). Otherwise, fall through to CLR.IDLE (enter RUN phase).

#### Phase 2: RUN Phase (Display Blank)

Only entered if the test at 0x0642 does **not** branch:

```
0x0643: 0A01  CLR.IDLE         ← IDLE = 0 (display blank)
0x0644: 0CD5  C<>D MX
0x0645: 0F24  C=C+1 MX
0x0646: 0921  IO=C+0 MANT
0x0647: 0A18  MOV KR[4..7],R5  ← Error display encoded
0x0648: 0CD5  C<>D MX
0x0649: 0A45  TST KR[4]
0x064A: 1018  JNC 0656         ← Conditional jump to 0x0656
0x064B: 0CD5  C<>D MX
0x064C: 0F24  C=C+1 MX         ← Additional increments (3 total vs TI-58C 1)
0x064D: 0F24  C=C+1 MX
0x064E: 0F24  C=C+1 MX
0x064F: 0CD5  C<>D MX
0x0650: 0A98  PRT.STEP         ← Printer step (differs from TI-58C)
0x0651: 0A0B  TST.BUSY
0x0652: 1008  JNC 0656         ← Another conditional jump
0x0653: 0213  B=B DP
0x0654: 0A10  WAIT D1
0x0655: 0A09  SET.IDLE         ← Re-enable display
```

**Key Differences from TI-58C:**
- **Three C+1 increments** (0x064C–0x064E) instead of one
- **PRT.STEP at 0x0650** instead of inner keyboard scan loop
- **Two conditional jumps** to 0x0656 (at 0x064A and 0x0652)

#### Inner IDLE Loop at 0x0656

Reached via branch from 0x0642 or 0x064A/0x0652:

```
0x0656: 0AE0  WAIT D14
0x0657: 0820  KEY 20
0x0658: 1839  JC 063C          ← Longer branch back to test
0x0659: 0AE0  WAIT D14
0x065A: 0820  KEY 20
0x065B: 183F  JC 063C          ← Branch back to test
0x065C: 0A45  TST KR[4]
0x065D: 0A55  TST KR[5]
0x065E: 0A65  TST KR[6]
0x065F: 0A75  TST KR[7]
0x0660: 1849  JC 063C          ← Final branch back to main test
```

**Behavior:** Extended keyboard scan with three rounds of WAIT+KEY operations, each with a conditional branch back to the main test at 0x063C.

#### Loop Cycle Summary

```
SET.IDLE (0x062B) → 
Keyboard scan 1 (0x062C–0x0633) → 
Keyboard scan 2 (0x0634–0x063B) → 
Main test (0x063C–0x0641) → 
Branch test (0x0642) →
  [If taken] → Inner IDLE loop (0x0656–0x0660) → Back to 0x063C
  [If not taken] → CLR.IDLE (0x0643) → Computation (0x0644–0x0652) → 
  SET.IDLE (0x0655) → Back to 0x0656 inner loop
```

Each cycle produces one visible **blink**: ~800 μs blank (RUN with PRT.STEP), ~4.2 ms+ visible (IDLE 4× throttle).

#### Key Structural Differences: TI-59 vs TI-58C

| Feature | TI-59 | TI-58C |
|---------|-------|--------|
| SET.IDLE location | 0x062B | 0x062C |
| Initial keyboard scan rounds | 2 | 1 |
| Main test location | 0x063C–0x0641 | 0x063D–0x063E |
| Branch condition | TST fB[9] at 0x0641 | TST fB[9] at 0x063D |
| C increments in RUN phase | 3 (0x064C–0x064E) | 1 (0x0641) |
| RUN phase instruction | PRT.STEP (0x0650) | Inner key scan (0x064B) |
| Inner IDLE loop rounds | 3 | 1 |
| Conditional jumps in RUN | 2 (0x064A, 0x0652) | 1 (0x0646) |

The TI-59 has a **more complex keyboard scanning pipeline** with additional rounds and conditional branches, suggesting more sophisticated debouncing or input handling during the blink cycle.
