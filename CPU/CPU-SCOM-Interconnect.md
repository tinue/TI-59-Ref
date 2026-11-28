# CPU/SCOM Interconnect Timing and Synchronization

Summary: How the CPU and the ROM/SCOM chips stay in step through IDLE: RUN and IDLE modes, state times, the display and keyboard phases.
Scope: TI-59, TI-58, TI-58C
Sources: SM-5859 pp.15-22, SLADKY-HW, US3900722
Status: draft

*Carried over from the first analysis of the ROM (2026, kept in the private TI-59-Material) and not re-checked against the current listings. Where it disagrees with [../Machines/Service-Manual-Facts.md](../Machines/Service-Manual-Facts.md), the other document wins; known conflicts are in [../Open-Questions.md](../Open-Questions.md).*

## Overview

The TI-59/58/58C CPU (TMC0501) and display/printer controller (SCOM, TMC0571) are **not independent**. Instead, they operate in tight synchronization via the **IDLE signal**, which controls the transition between RUN mode (CPU computing) and IDLE mode (display active, waiting for keyboard input).

This document analyzes the timing relationships shown in the TI-59/58 timing diagram.

---

## Key Signals

| Signal | Source | Purpose |
|--------|--------|---------|
| **IDLE** | CPU | Synchronization flag; 1=IDLE mode, 0=RUN mode |
| **Digit Counter (D0–D15)** | CPU | Selects which display position is strobed (16 positions per scan cycle) |
| **EXT** | SCOM/CPU | External/display data bus |
| **IRG** | SCOM | Instruction rounding/gating signal (controls instruction timing during display mode) |
| **φ (phi)** | Oscillator | Master clock (455 kHz on TI-59) |

---

## Display Mode Synchronization

### Timing Relationship

From the TI-59/58 hardware manual (instruction description for SET.IDLE):

> **Set IDLE bit.** To work properly, this instruction must be preceded with `WAIT D1`. Transition from RUN to IDLE mode is used to synchronize SCOM digit counter to CPU digit counter. If this instruction is not executed in the right digit cycle, digit counter in CPU and SCOM differ; display and keyboard results are unpredictable.

This means:

1. **Dual digit counters:** Both the CPU and SCOM have independent digit counters (D0–D15) that must stay synchronized
2. **Synchronization event:** The RUN→IDLE transition (triggered by `SET IDLE`) is the **synchronization point** that aligns the two counters
3. **Precondition:** Before issuing `SET IDLE`, the CPU must execute `WAIT D1` to ensure it's at digit 1 when the transition occurs
4. **Consequence of misalignment:** If `SET IDLE` is issued at the wrong digit phase, the SCOM's counter diverges from the CPU's, causing:
   - Display to show wrong digit positions lit
   - Keyboard scanning to target wrong rows
   - Overall unpredictable behavior

### Synchronization Sequence

```
Phase 1: Preparation (RUN mode)
1. CPU executes WAIT D1
   ↓ (CPU stalls; digit counter cycles: 15→14→...→2→1)
2. Digit counter reaches 1 (D1 active)
   ↓
3. CPU resumes execution at next instruction (digit counter still at 1)

Phase 2: Transition (RUN→IDLE)
4. CPU executes SET IDLE
   ↓ (IDLE signal: 0→1 at digit 1)
5. SCOM detects RUN→IDLE transition
   ↓
6. SCOM synchronizes its internal digit counter to CPU's digit counter (both at D1)
   ↓
7. Display Mode begins; both counters now advance in lockstep
```

**Why digit 1?**
- The hardware manual specifies `WAIT D1` as the synchronization point
- SCOM likely samples the CPU's digit counter when IDLE transitions
- Digit 1 is the chosen stable point; if SCOM catches the counter anywhere else, they diverge
- The ROM code consistently uses this pattern, confirming it's a hard requirement

**If synchronization fails:**
- SCOM's counter is offset from CPU's counter
- Each display position gets mapped to the wrong digit row
- Keyboard scans target wrong rows
- Display shows seemingly random segments lit at wrong positions
- Behavior remains unpredictable until next IDLE entry

---

## Calculate vs. Display Mode

### Calculate Mode (IDLE = 0, RUN)

- CPU executes instructions at full speed (~14,219 instructions/sec on TI-59)
- SCOM is **dormant** or in a low-power state
- Display is **blanked** (LED segments dark)
- Digit counter still cycles, but SCOM ignores it
- Keyboard scanning may be active (depending on instruction)

### Display Mode (IDLE = 1)

- CPU executes instructions at 1/4 speed (~3,555 instructions/sec on TI-59) — this is the "IDLE divisor"
- SCOM is **active**; continuously multiplexes display positions D0–D15
- Display is **visible** (LED segments lit according to A/B register contents)
- Digit counter advances slowly (one per instruction at reduced speed)
- One complete scan cycle (16 positions): 16 instructions × (1/3,555 sec) ≈ **4.5 milliseconds**

---

## Digit Counter Role in Display

The digit counter (D0–D15) serves multiple roles:

1. **Multiplexing:** Selects which display position (position 2–13, mapped to D0–D15) is strobed in SCOM's Display Mode
2. **Keyboard row selection:** In `WAIT Dn` and `KEY xx` instructions, the digit counter determines which keyboard row is scanned
3. **Synchronization point:** The CPU synchronizes to specific digit values (e.g., `WAIT D1`) before mode transitions
4. **Timing reference:** Instructions like `WAIT D0` (wait until digit wraps to 0) allow the CPU to know when a complete display scan has occurred

The digit counter cycles **continuously** regardless of IDLE state, but:
- In RUN mode: advances once per instruction (very fast)
- In IDLE mode: advances once per instruction (at reduced speed due to 4× divisor)

---

## Digit Counter Synchronization Requirement

### Two Independent Counters

The hardware has **two separate digit counters**:

| Counter | Location | Role | Dependency |
|---------|----------|------|------------|
| **CPU digit counter** | TMC0501 (CPU chip) | Selects instruction cycle phase; gates CPU operations | Advances every instruction |
| **SCOM digit counter** | TMC0571 (SCOM chip) | Selects which display position to strobe; gates keyboard row scanning | Advances independently during Display Mode |

During RUN mode, the SCOM counter is **inactive** (held or running at its own rate). Only when IDLE=1 does the SCOM counter actively multiplex the display.

### Synchronization via IDLE Transition

The RUN→IDLE transition (`SET IDLE` instruction) is the **only opportunity** for the SCOM to resynchronize its counter to the CPU's counter. The protocol:

1. CPU ensures its digit counter is at D1 (via `WAIT D1`)
2. CPU executes `SET IDLE` (RUN→IDLE transition)
3. SCOM **samples the CPU's digit counter** at the rising edge of IDLE
4. SCOM's counter is set to match the CPU's (both at D1)
5. From this point, both counters advance in lockstep during Display Mode

### Consequences of Misalignment

If `SET IDLE` is issued when the CPU digit counter is **not** at D1:

| CPU Counter | SCOM Counter After Sync | Offset | Result |
|------------|------------------------|--------|--------|
| D1 (correct) | D1 | 0 | ✓ Display and keyboard work correctly |
| D0 | D0 | -1 | Display position off by 1; keyboard rows misaligned |
| D2 | D2 | +1 | Display position off by 1; keyboard rows misaligned |
| Dn (arbitrary) | Dn | Variable | Complete unpredictable behavior |

Once desynchronized, the SCOM counter remains offset until the **next IDLE entry** (which requires another `WAIT D1` + `SET IDLE` sequence to resynchronize).

---

## SCOM Update Points

The hardware timing shows **two character/display update points**:

| Point | Trigger | Purpose |
|-------|---------|---------|
| Character 1 (early) | During Calculate Mode setup | Load first display data |
| Character 2 (late) | During Display Mode scan | Update display during idle |

These correspond to the ROM's use of multiple `PRT.OUT`, `PRT.FUNC`, `PRT.STEP`, and `PRT.GO` instructions at different points in the control flow.

The diagram shows:
- **PRINT INSTRUCTION** phase: Character data loaded (X CHARACTER, STEP INSTRUCTION labels)
- **STATE TIME** phase: Transition to display or calculation mode

---

## Emulator Implementation Notes

The emulator (Calc-U-59) approximates this behavior by:

1. **Using digit==0 as a Display Mode "tick":** Each time `digit == 0` in the CPU cycle, the emulator:
   - Decays all afterglow counters
   - Captures display snapshot (A/B registers, R5, zero-suppression state)
   - Seeds new afterglow for active positions
   
2. **IDLE flag management:** The emulator respects the IDLE flag for:
   - Clock divisor (4× speed reduction during IDLE)
   - Display blanking threshold (3 consecutive non-IDLE cycles blank the display)

3. **Synchronization:** The emulator doesn't enforce `WAIT D1` before `SET IDLE`, but relies on the ROM always doing this correctly. The CPU thread and UI thread (60 Hz) run asynchronously; display snapshots are computed on-demand.

### Approximation Validity

The digit==0 boundary approach is valid because:
- It coincides with SCOM's scan cycle completion (~4.5 ms = full 16-digit multiplexing sweep)
- It's called during IDLE mode when SCOM is active
- It accurately models the timing of display updates relative to CPU instruction execution

However, it **abstracts away** the true hardware trigger (IDLE transition) in favor of a simpler CPU-cycle-based model.

---

## Model Variations: Synchronization Across Calculators

Recent analysis of historical technical documentation reveals that **different calculator models use different digit positions for synchronization**:

### SR50 (TI-58/58C predecessor)

From the SR50 ROM disassembly:
```
0x00d0  0x0af0    Wait   Digit (15)
0x00d1  0x0a09    Set    Idle (0)
```

The SR50 uses **`WAIT DIGIT(15)`** before `SET IDLE`, not `WAIT D1`. This suggests the synchronization trigger may be **model-specific** based on the ROM's execution timing.

### Digit Counter Operation

The digit counter decrements with each microcode cycle:
```
D15 → D14 → D13 → ... → D2 → D1 → D0 → D15 (wraparound)
```

Different keyboard scanning operations occur at specific digit positions:
- **D15** or **D14**: Initial keyboard scan setup
- **D7**, **D6**: Special function key detection (e.g., GTO)
- **D0**: Final digit scan or wrap-around point

This explains why keyboard scan sequences in the ROM target specific digit values—they synchronize with SCOM's multiplexing cycle.

### Keyboard-Display Synchronization Mechanism

The keyboard system is a **collaboration of D-Lines and K-Lines**:

| Component | Source | Purpose |
|-----------|--------|---------|
| **D-Lines (D0–D15)** | SCOM (TMC0571) | Multiplex digit selection; selects which row is being scanned |
| **K-Lines (KN–KT)** | ALU (TMC0501) | Keyboard input sensing lines (physical key connections) |

The synchronization occurs via the microcode instruction sequence:
1. **CPU executes `WAIT Dn`** where `n` varies by model (15 for SR50, 1 for TI-59)
2. **CPU executes `SET IDLE`** at that specific digit
3. **SCOM samples CPU's digit counter** at the IDLE transition
4. **Both counters lock in phase** for the duration of IDLE mode

Once synchronized, keyboard scanning reads K-Lines at the correct D-Line positions, ensuring proper key detection across the 16 rows.

---

## Real-World Example: Decoder.asm (Intentional Misalignment)

The Calc-U-59 repository includes `examples/assembly/Decoder.asm`, a program that **intentionally misaligns the digit counters** to exploit the hardware behavior.

### What the Program Does

```asm
0AC0    WAIT    D12        ; ← Waits at digit 12, not digit 1!
0A09    SET     IDL        ; ← Sets IDLE while at digit 12
```

Instead of the canonical `WAIT D1` + `SET IDLE`, this program uses `WAIT D12`. This causes:

1. **Counter misalignment:** When SCOM syncs, it catches the CPU counter at D12, not D1
2. **Offset of 11 positions:** SCOM counter = D12, CPU counter continues normally
3. **Display mapping shifts:** LED strobe cycles get out of phase with segment data
4. **Result:** The B register's **DPT nibble** (which normally controls decimal-point position) gets displayed as a **regular 7-segment digit**

### Why This Is Useful

The DPT field is a 4-bit hex value (0x0–0xF), so displaying it as a digit exposes all 16 possible 7-segment combinations. The program increments DPT through all values, testing every possible segment pattern.

The display format shown is: `BB.AAX`
- `BB` = B.DPT value (0–15)
- `AA` = A.DPT value (incremented for each key press)
- `X` = resulting 7-segment glyph for that combination

### Keyboard Behavior Under Misalignment

The comment warns: "Because of illegal synchronization, some keys behave strange!"

When digit counters are misaligned by 11 positions:
- **RCL** key causes CPU reset (wrong dispatch address)
- **LRN row** doesn't work (wrong row is scanned)
- **BST row** detects odd behavior (key detection is phase-shifted)
- Holding keys produces different behavior due to scan cycle offset

The misalignment causes keyboard row scanning to target the wrong physical rows, producing unpredictable key behavior.

### Emulator Cannot Handle This

The Decoder.asm comment documents why the emulator fails:

> "The emulator's display on the other hand is a **phase-independent snapshot** taken at digit == 0. This copies the whole A/B register arrays unconditionally at digit 0. The phase shift from WAIT D12 has zero influence on which index lands in which slot. The display always shows expected content; the DPT-as-digit trick is invisible."

**Why the emulator approximation breaks down:**

1. **Display snapshot at digit==0:** The emulator captures A/B arrays at a fixed point in the cycle, regardless of counter alignment
2. **No phase shift modeling:** The emulator doesn't track which SCOM strobe position corresponds to which CPU register index
3. **Keyboard scanning simplified:** Keyboard reads don't model the phase shift, so all keys are read from correct rows

**What would be needed to fix it:**

The emulator would need to:
- Model the SCOM's independent digit counter explicitly
- Track the offset between CPU counter and SCOM counter
- Rotate/shift which A/B indices correspond to which display positions based on the offset
- Apply the same phase shift to keyboard row scanning

This is noted as "significant rework" in the source comments and remains a known limitation.

### Takeaway

Decoder.asm proves that the hardware really does have two independent digit counters and that they **must** be synchronized at digit 1. The emulator's digit==0 snapshot simplification works for correctly-written ROM code but fails for programs that intentionally exploit the synchronization mechanism.

---

## References

- Hardware source: TI-59/58 Timing Diagram (timing relationships between φ, IDLE, D0–D15, EXT, IRG)
- Hardware manual: p.3–4 (Display synchronization requirements)
- ROM pattern: All mode-transition code uses `WAIT D1` before `SET IDLE`
- Emulator: `Core/TMC0501.cpp` lines 938–965 (digit==0 display snapshot and afterglow seeding)
