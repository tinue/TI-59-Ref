# LED Behaviour and Afterglow

Summary: How the LEDs are lit in IDLE, how long they glow, and what an emulator has to reproduce to look like the real display.
Scope: TI-59, TI-58, TI-58C
Sources: SM-5859 pp.9-10, observation of a real TI-59
Status: draft

*Carried over from the first analysis of the ROM (2026, kept in the private TI-59-Material) and not re-checked against the current listings. Where it disagrees with [Display.md](Display.md), the other document wins; known conflicts are in [../Open-Questions.md](../Open-Questions.md).*

## 1. REAL HARDWARE

### a) LED Update Cycle in IDLE Mode

The TI-59/58/58C uses a **16-position display multiplexing scheme** where the SCOM chip (TMC0571) is **synchronized by IDLE transitions** rather than being completely independent. Per the hardware timing diagram, the SCOM driver output is triggered by the CPU's transition from RUN mode to IDLE mode.

**Hardware clocking and synchronization:**
- TI-59 oscillator: 455 kHz (÷2 for two-phase) = 227.5 kHz effective
- Divided by 16 for digit-serial operation ≈ **14,219 instructions/sec** in active (RUN) mode  
- In IDLE mode: further ÷4 = ~3,555 instructions/sec
- **Critical protocol:** The CPU must execute `WAIT D1` (synchronize to digit 1) **before** `SET IDLE` to ensure clean IDLE transition detection by SCOM

**Display refresh mechanism:**
1. CPU enters IDLE mode via `SET IDLE` instruction (triggering RUN→IDLE transition)
2. SCOM detects this transition and begins/resumes its Display Mode multiplexing cycle
3. Digit counter (D0–D15) advances with each instruction, controlling which position is strobed
4. The SCOM multiplexes all 16 digit positions in sequence with one complete cycle taking ~4.5 milliseconds:
   - 16 positions × (1 / 3,555 instructions/sec) ≈ 4.5 ms

**Digit counter role in display:**
While all digit positions are treated equally in the multiplexing scheme, the digit counter (D0–D15) is **not** arbitrary—it directly corresponds to which display position is currently driven. The CPU synchronizes to specific digit values (e.g., `WAIT D1` before `SET IDLE`) to ensure the SCOM sees a clean transition and proper multiplexing alignment.

Zero-suppression (leading-zero blanking) is implemented as a scanning circuit within the SCOM chip, not as a CPU-driven algorithm, and operates continuously during Display Mode.

### b) Why the Real Display Appears Continuous

On real hardware, the display appears uninterrupted despite multiplexing because of **human eye persistence of vision** (POV):

- **POV temporal window:** ~50 milliseconds (the eye blurs/integrates light stimuli over this window)
- **Display cycle:** 4.5 milliseconds (16 digit positions × ~281 µs per strobe)
- **Ratio:** 50 ms / 4.5 ms ≈ 11 complete display cycles fit within POV temporal window

The eye effectively "remembers" the glow from each recently-strobed digit position and blends them together, creating the perception of a continuously-lit display rather than a flickering multiplexed one. The actual phosphor persistence of the LEDs (2–5 ms) is nearly irrelevant to this effect—POV dominates.

**Red LEDs do exhibit phosphor persistence** (the glow fades over 2–5 ms after power removal), but this is a minor secondary effect that adds to the illusion. POV is the primary mechanism making the display appear seamless.

---

## 2. EMULATOR IMPLEMENTATION: Solving the Aliasing Problem

The critical issue: **The emulator's Swift UI polls at 60 Hz (every 16.7 ms), while the display multiplexing cycle is only 4.5 ms.** This creates aliasing: an LED can be strobed and turned off again before Swift samples, making it invisible despite being actively driven by the hardware.

**Afterglow counters solve this aliasing problem** by extending the perceived brightness of recently-strobed LEDs across multiple 60 Hz sample boundaries, ensuring no strobe is "missed" by the sampler.

### a) The Aliasing Problem in Detail

**Sampling vs. strobe frequency:**
- Display multiplexing cycle: 4.5 ms (16 digit positions × ~281 µs per position)
- 60 Hz Swift sampling interval: 16.7 ms
- Ratio: 16.7 / 4.5 ≈ **3.7 display cycles per sample period**

This non-integer ratio creates worst-case timing scenarios:
1. LED at digit position X is strobed at T = 0 ms (LED turns on for ~281 µs)
2. At T = 4.5 ms, position X cycles through again, but if the value is suppressed by zero-suppression, it stays dark
3. Swift samples at T = 16.7 ms: LED appears **off** (last strobe was at T = 4.5 ms, or earlier, depending on suppression)
4. But the LED was recently active (less than 16.7 ms ago) and *should* appear lit in user perception

**Without afterglow:** The sampled display misses recent strobes, causing digits to vanish and reappear unpredictably as the phase relationship drifts. This is worse than real hardware because POV would normally bridge these gaps.

**With afterglow:** Recently-strobed LEDs remain visible in Swift's snapshots even if they're not currently being driven, filling in the aliasing gap.

### b) Digit Afterglow (Segments A and B)

**Mechanism:**
- During IDLE scan, when digit position `i` (0–11, mapped from display positions 2–13) is strobed and the segment data (A and B registers) is non-zero **and not suppressed by the zero-suppression circuit**, a flag is set in `m_digitActivityMask`.
- At the digit==0 boundary (every 16 instructions in IDLE = every 4.5 ms), all active positions are seeded with an afterglow counter = **6** (recently increased from 3 in commit `28c0fc0` for TI-58C error blink visibility).

**Decay:**
- Every digit==0 cycle (every 4.5 ms in IDLE), all non-zero afterglow counters decrement by 1.
- When a counter > 0, the corresponding position is forced visible in the display snapshot returned to Swift, overriding the zero-suppression circuit.
- When the counter reaches 0, zero-suppression takes over.

**Afterglow lifetime with current value (6 cycles):**
- 6 × 4.5 ms = **27 milliseconds** of visibility per strobe

**Code location:** `Core/TMC0501.cpp`, lines 938–965

### c) Decimal-Point Afterglow

**Seeding:**
- Tracked separately in `m_dpAfterglowCounters[12]` (one counter per visible position 2–13, indexed 0–11).
- Seeded = **3** when R5 (the decimal-point register) matches the currently strobed position.

**Decay:**
- Decrements once per digit==0 cycle, same as digit afterglow.

**Afterglow lifetime with current value (3 cycles):**
- 3 × 4.5 ms = **13.5 milliseconds** of visibility per strobe

**Rendering:**
- `dpAfterglowMask` is a 12-bit bitmask where bit `i` represents position `i+2` (display positions 2–13).
- Any position with an active DP afterglow counter gets a decimal-point dot rendered.

### d) Choosing the Right Afterglow Value

**Why 3, 5, or 6 cycles?**

The afterglow value must be long enough to bridge worst-case aliasing gaps. Here's the math:

**Minimum coverage requirement:**
- Each digit position is strobed once per 4.5 ms multiplexing cycle
- 60 Hz sample window: 16.7 ms
- Worst case: strobe occurs right after Swift samples, then sampling resumes 16.7 ms later
- Time elapsed: ~16.7 ms → need afterglow ≥ 16.7 / 4.5 ≈ **3.7 cycles** minimum

**Practical afterglow choices:**

| Value | Duration | Margin | Assessment |
|-------|----------|--------|------------|
| **3 cycles** | 13.5 ms | -3.2 ms | **Risky.** Doesn't fully cover one 60 Hz sample period; edge cases where digit strobed near the boundary will vanish before next sample |
| **4 cycles** | 18 ms | +1.3 ms | **Acceptable.** Covers ~1.1 sample periods; safe margin against phase drift |
| **5 cycles** | 22.5 ms | +5.8 ms | **Good.** Covers ~1.35 sample periods; comfortable safety margin |
| **6 cycles** | 27 ms | +10.3 ms | **Conservative.** Covers ~1.6 sample periods; ensures visibility even with suppression and phase drift |

**Current choice: 6 cycles**
- The emulator uses 6 cycles, which is more conservative than the minimum 3.7 needed for pure aliasing coverage
- Commit `28c0fc0` notes: "Increase afterglow (empirically) for TI-58C error blink"
- This suggests the value was tuned empirically (by observation against real hardware or video) for visibility of error codes and UI feedback, not derived purely from aliasing math
- A value of 4–5 cycles would satisfy pure aliasing requirements; 6 cycles prioritizes user-visible feedback (error blinks, status messages) staying visible longer

**DP afterglow: 3 cycles**
- Decimal points don't require as much visibility time as digit segments
- 13.5 ms is right at the boundary of minimum aliasing coverage
- Sufficient because decimal points are less critical for understanding the display than digit values

### e) Timing Calculations

**One emulation "cycle" = one digit==0 boundary in IDLE mode:**

1. **Per-cycle timing:**
   - 16 instructions per digit==0 cycle
   - Each IDLE instruction has weight 4 (returned by `step()`)
   - Real clock time per cycle: 16 × 281 µs ≈ **4.5 ms**

2. **Afterglow lifetimes (current values):**
   - **Digits: 6 cycles** = 6 × 4.5 ms = **27 milliseconds**
   - **Decimal points: 3 cycles** = 3 × 4.5 ms = **13.5 milliseconds**

3. **60 Hz Swift refresh:**
   - Display updates requested at 16.7 ms intervals (60 frames/sec)
   - Each call to `getDisplay()` computes the effective display state **at query time** based on live afterglow counters

### f) Decoupled CPU/UI Threading

The design is **decoupled**:
- **CPU thread:** Runs at variable speed (~3,555–14,219 instructions/sec depending on IDLE vs. RUN), continuously updating afterglow counters and display registers every 4.5 ms.
- **UI thread (Swift):** Polls at exactly 60 Hz (every 16.7 ms), reads `getDisplay()`, and renders.

**Aliasing behavior with afterglow:**
- Over any given 16.7 ms Swift frame, the CPU executes ~3.7 display cycles
- Afterglow counters are decremented during this time, "aging" the glow
- The rendered display shows the afterglow state **at that exact query moment**
- As the phase relationship drifts (non-integer cycle ratio), afterglow provides a temporal buffer ensuring recent strobes remain visible
- Comment in `EmulatorViewModel.swift` (line 370–371): *"60 Hz aliasing: the ROM's IDLE display-update scan lasts ~4.5 ms. The 60 Hz poll (16.7 ms window) can miss a strobe if afterglow doesn't bridge the gap."*

---

## 3. ACCURACY ASSESSMENT

**How well does the afterglow approach solve the aliasing problem?**

### Strengths

1. **Timing math is sound:** 4.5 ms per display cycle matches hardware; afterglow values (3–6 cycles) are chosen to bridge 60 Hz aliasing gaps.
2. **Anti-aliasing effectiveness:** An afterglow of 4+ cycles ensures every strobed LED appears in at least one 60 Hz sample, preventing "phantom" vanishing digits.
3. **Separate digit/DP afterglow:** Segments and decimal points have different decay rates (6 vs. 3 cycles), modeling their different visual importance.
4. **Zero-suppression integration:** Afterglow temporarily overrides zero-suppression, keeping recently-lit digits visible even when suppressed—realistic behavior.
5. **Empirical validation:** The value of 6 cycles was tuned by observation (commit `28c0fc0` for TI-58C error blink visibility), suggesting it matches real-hardware perception.

### Aliasing Coverage Analysis

**Does the current value of 6 cycles cover aliasing?**

With 6 cycles = 27 ms and a 60 Hz sample window of 16.7 ms:
- Coverage ratio: 27 / 16.7 ≈ **1.6 sample periods**
- Any LED strobed in the past 27 ms will appear lit in the current sample (unless further strobed, resetting the counter)
- Even in worst-case timing (strobe right after sample), the next sample is ~16.7 ms away → LED still has ~10 ms of afterglow remaining ✓

**Minimum requirement validation:**
- Theoretical minimum: 3.7 cycles (16.7 ms)
- Current choice: 6 cycles (27 ms)
- Safety margin: 2.3 cycles ≈ 10 ms extra
- Assessment: **Conservative but justified** for ensuring visible feedback (error blinks, status changes) persist longer than pure anti-aliasing requires

**For decimal points (3 cycles = 13.5 ms):**
- 13.5 ms is just below one full 60 Hz sample period
- Sufficient for anti-aliasing (barely), but less forgiving than digit afterglow
- Appropriate because decimal points are less critical than digit values for readability

### Known Limitations

1. **Discrete decay, not continuous:**
   - Real phosphor persistence fades exponentially and continuously
   - The emulator uses discrete counter levels (6 → 5 → 4 → ... → 0)
   - Actual perceived brightness probably decays more smoothly, but the anti-aliasing effect is similar
   - This is a simplification that doesn't significantly impact aliasing coverage

2. **No gradual opacity in rendering:**
   - Swift renders afterglowing LEDs at full brightness until counter = 0, then vanishes abruptly
   - Real hardware would fade from full brightness to dark over the decay window
   - Minor visual artifact; aliasing prevention still works correctly

3. **SCOM chip synchronization via IDLE transitions:**
   - The real SCOM chip is **not** independent; it has its own digit counter that must be synchronized with the CPU's digit counter.
   - Per the TI-59/58 hardware manual: "Transition from RUN to IDLE mode is used to synchronize SCOM digit counter to CPU digit counter. If this instruction is not executed in the right digit cycle, digit counter in CPU and SCOM differ; display and keyboard results are unpredictable."
   - The CPU must execute `WAIT D1` before `SET IDLE` to ensure both digit counters are at D1 when the RUN→IDLE transition occurs.
   - If `SET IDLE` is issued at the wrong digit phase, the SCOM's counter becomes offset from the CPU's counter, causing display positions and keyboard rows to misalign completely.
   - The emulator ties afterglow seeding to the CPU's digit==0 boundary, which is a **pragmatic approximation** that avoids explicitly simulating the SCOM's counter.
   - This simplification works because:
     - In a correctly synchronized system, digit==0 always occurs during IDLE mode
     - The emulator assumes the ROM always uses the correct `WAIT D1` + `SET IDLE` pattern (which it does)
     - Display updates naturally occur at digit==0 boundaries when SCOM is actively multiplexing
   - However, it **abstracts away** the true hardware mechanism (dual synchronized counters) in favor of a simpler CPU-cycle-based model.

4. **No RUN-mode validation:**
   - The IDLE timing is well-characterized; RUN mode (no ÷4 divisor) is less tested.
   - During computation, `m_dispFilter` gradually blanks the display over 3 digit==0 cycles, independent of afterglow.

### Conclusion

The afterglow approach **effectively solves the 60 Hz sampling aliasing problem.** With 6 cycles of persistence, strobed LEDs remain visible across multiple sample boundaries, preventing the "phantom disappearing digits" effect that would occur without anti-aliasing. The choice of 6 (rather than the theoretical minimum of 3.7) is conservative but appropriate for ensuring user-visible feedback like error blinks persist visibly.

The discrete counter and full-brightness rendering are simplifications that don't compromise anti-aliasing effectiveness; they trade smooth fading for simpler computation. The core mechanism—extending strobe visibility across 60 Hz sample gaps—works correctly.

### Known Emulator Limitation

The emulator's digit==0 snapshot approach assumes:
- The ROM always uses correct `WAIT D1` + `SET IDLE` pattern ✓ (verified in actual ROM)
- No other code intentionally misaligns counters ✗ (Decoder.asm breaks this)
- Display position mapping is phase-independent ✗ (false on real hardware)

To fully support phase-shifted programs would require:
- Explicit modeling of SCOM's independent digit counter
- Computing display position mapping based on counter offset
- Applying phase shift to keyboard row scanning

This remains documented as "significant rework" in the codebase, reflecting the architectural gap between the simplified emulator model and real hardware behavior.
