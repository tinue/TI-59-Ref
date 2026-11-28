# Clocks of the TI-59, TI-58 and TI-58C

Summary: Clock source and rate of each model (resonator, the TI-58C's DSCOM oscillator), idle divide, per-unit rates, stability.
Scope: TI-59, TI-58, TI-58C
Sources: DM-TP0240, DM-TMC0580, DM-TMC0560, SLADKY-HW p.6, SM-5859 pp.4-5, HW:2026-10-20..24 (own TI-59, unit B, unit A)
Status: measured

## TI-59 and TI-58 (TP0240-family clock chip + ceramic resonator)

- Datamath's TP0240 page (http://www.datamath.org/Chips/TP0240.htm):
  TP0240/TP0300/TP0301/TP0301A/TP0335 for TI-58, TI-58C, TI-59; resonator
  ±1%; PHI = f/2 running, f/8 idle (÷4 while /IDLE is active). TI-59 455 kHz,
  TI-58 384 kHz. Service manual (per the user): "the TI-58 can use a 384 kHz
  resonator which is the preferred part", so a TI-58 is 455 or 384 kHz, never
  400.
- Sladký, *HW guide for calculators TI-58/59* (2014), p. 6: an instruction
  takes ≈70 µs calculating, ≈280 µs in display mode. 455 kHz ÷ 2 ÷ 16 =
  14,219 instructions/s, idle 3,555/s.
- **Own TI-59, logic analyser on the clock chip (2026-10-20).** Pins 4 and 10
  (both labelled "CLK 1" in schematics found online, which is wrong) are
  PHI1 and PHI2: non-overlapping ≈1.2 µs low pulses, PHI2 one resonator period
  after PHI1.
  - Idle: 56.691 kHz = f/8 → f = 453.5 kHz (−0.33%). Running: 226.63 kHz =
    f/2 → 453.26 kHz. Run/idle ratio 3.998: idle ÷4 confirmed.
  - Shape: running, PHI1 and PHI2 alternate one resonator period (≈2.2 µs)
    apart, period 4.33 µs. Idle keeps the same PHI1→PHI2 pair and omits the
    next three pairs (period 17.6 µs).
  - Single-period cursor readings are quantised by the analyser's ≈6 MHz
    sampling (±0.17 µs ≈ ±4%): use the averaged frequency.
  - The error blink (0.899 s on the PC-100C) gives 454.0 kHz with the
    emulator's instruction count: agrees with the analyser to 0.1%.
- **TI-58 (unit A's owner), blink videos 2026-10-21:** implied clock 384.6 /
  384.7 kHz, so the 384 kHz part.

## TI-58C (no clock chip: the DSCOM's own oscillator)

The TI-58C board (photo of unit B, 2026-10-23) has no clock chip and no
resonator: TC5047AP (RAM, glass diode above it), TMC0591 (RAM interface),
CD2401 with the CD2400 piggyback under it (all pins in parallel, every pin of
both packages soldered through, pin 14 included — visual inspection
2026-10-24), TMC0501, and an 8-pin TMC0573NL with an 82 pF ceramic and a small
resistor next to it, beside a 47 µF tantalum and a TO-92 transistor.

- **CD2400/CD2401 are TMC0580 DSCOM dies**
  (http://www.datamath.org/Chips/TMC0580.htm). The TMC0580 has a two-phase
  clock generator on an extra bond pad (CLK), specified for PHI1/PHI2 up to
  230 kHz; its rate is set by a resistor to VGG (internal capacitor), a
  resistor to VGG plus a capacitor to VSS, or a PZT resonator to VSS. In the
  28-pin package CLK and digit line D0 share pin 14, so a chip bonded for its
  oscillator has no D0.
- **Pin 14 of the stack carries no digit pulses** (D0 would be ≈12.4 kHz) but
  the oscillator's timing node: narrow positive spikes of varying height.
  **PHI = oscillator ÷ 4**: captured together, every PHI1 period holds exactly
  four pin-14 cycles. A probe on pin 14 loads the node and halves the rate
  (PHI1 then 104.6 kHz = pin14/4, the error blink takes twice as long), so the
  free-running oscillator (≈4 × PHI ≈ 790 kHz) cannot be observed directly.
  The per-cycle spread on pin 14 is edge-timing noise; sums of four cycles are
  steady.
- **TMC0573 = 8-pin BROM** (TI-58C BROM 6; datamath
  http://www.datamath.org/Chips/TMC0560.htm): pin 1 VGG, 2 VDD, 3 IRG out,
  4 IDLE in, 5 EXT in, 6/7 clock inputs (PHI2/PHI1), 8 common. Pins 6 and 7
  carry the same PHI as pin 4 of the printer connector — a clock input, not
  the clock source (it was a candidate for a while).
- **No idle slow-down.** The ÷4 idle divide of the TI-59/58 is done by the
  TP0240, which watches /IDLE. The TMC0580's oscillator has no such divider:
  the TI-58C runs idle instructions at full speed. Unit A's scope video shows
  PHI steady at 194.7 kHz in idle and during the error blink.
- **Consequence in the ROM:** the TI-59/58 sense the PC-100 cradle by a diode
  between D0 and KP. Without D0 the TI-58C ROM moved the printer-present test
  to D10 and rebuilt its idle loop around it.
- Datamath's TP0240/TMC0580 pages list the TI-58C with a TP0240 and a D0
  bond-out and say it does not use the oscillator; the boards show otherwise. Reported to the museum's curator, who
  agreed to correct the pages (2026-11-28).
- Not known: which of the two dies wires CLK to pin 14 (no D0 pulses seen, so
  neither drives D0 there), which parts set the rate, the nominal rate, and what
  moves it between sessions.

**Rate per unit** (an R or RC oscillator has no standard frequency; all are
within the 230 kHz PHI limit):

| Unit | PHI | Measured |
|---|---|---|
| A | 194.7 kHz | scope on PHI at 20 µs/div; error blink 0.9185 s stand-alone, 0.7234 s on the PC-100C (implied 390.2 / 389.3 kHz base) |
| B | 196.1–197.8 kHz | analyser on PHI1 (printer connector pin 4), five readings over two days; error blink 0.9090 s stand-alone, 0.7140 s on the PC-100C (one session, PHI 197.2 kHz) |
| C | ≈200 kHz | error blink 0.896 s only |

Scope readings of unit A at 5 µs/div read ≈2.8% high (≈200 kHz); the same
video's blink gives ≈389.6 kHz. Don't trust a still frame's frequency readout.

**Stability (unit B).** The rate wanders ≈0.8% between readings hours or days
apart (PHI1 196.14 to 197.8 kHz) but holds within a session:

- Saleae capture during the error blink (7.7 s): mean 196.360 kHz, square
  modulation in step with the blink: lit 196.353, dark 196.367 kHz (68 ppm
  from the LED load), plus 40 ppm downward drift.
- Same bench supply: blink 196.36, idle 196.417, block loop 197.066 kHz.
- Supply voltage: 4.4 V and 4.1 V read "very similar" on one day.
- **Needs a clean supply:** on the TI charger without its battery pack the
  display shows deep 100 Hz ripple (some 120 fps frames fully dark) and the
  error blink slows by 0.3% (0.912 vs 0.909 s). Measure with the pack in, or
  with a bench supply on the battery terminals. The analyser probe on the
  printer connector may shift the rate slightly.

**The TI-58C runs instruction-exact against the emulator.** Unit B, bench
supply, Saleae channel 0 = PHI1, channel 1 = IDLE (both on the printer
connector), program `2 STO 00` then a loop of these blocks. PHI1 cycles
between Pause starts ÷ 16, identical to the emulator in every block and every
cycle:

| Block | Instructions |
|---|---|
| `Pause Pause` (start to start) | 2,032 |
| 20 × `Nop`, `Pause` | 6,256 |
| 10 × `RCL 00`, `Pause` | 16,416 |
| 10 × `STO 00`, `Pause` | 16,432 |
| 10 × (`x²` `√x`), `Pause` | 16,720 |
| `GTO 000`, `Pause` | 3,392 |

IDLE pulses ≈5 µs low once per instruction and stays low (≈76 µs) for a whole
instruction while the CPU is idle. Each `Pause` holds the display for exactly
1,489 IDLE instructions. The error blink is 11,200 instructions per period
stand-alone and 8,800 on the PC-100C (it blinks *faster* with the printer).

This rules out, for the TI-58C: a different ROM path, extra cycles or a HOLD
per RAM access (`MEMRD`/`MEMWR`), different `WAIT`/`KEY` timing, slower
fetches from one ROM chip, a load-dependent clock. A video of the same loop
had looked 0.45% slow after normalising to a blink filmed 20 minutes
earlier: that was the clock's wander between sessions.

ROM chip address ranges (TI-58C): DSCOM = 2,560 words, BROM 1,024: chips
0000–09FF / 0A00–13FF / 1400–17FF (BROM 6); chip select = top 3 address bits
on EXT, mask-programmed per chip. The block loop runs 20–26% of its
instructions from 0A00–13FF, the error blink none.
