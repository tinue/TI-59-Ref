# Card Read Timing

Summary: How long a real card pass takes (audio of a TI-59), the ROM's reads per pass, and how the TMC0594 paces the CPU (HOLD).
Scope: TI-59
Sources: HW:2026-11-02 audio (own TI-59), SLADKY-HW pp.2, 5, 7, 20-21, US4006455, DM-TMC0594
Status: measured

## A read pass, from audio (2026-11-02)

Two recordings of the own TI-59 reading a card: pushed straight in, and with
the motor left to ramp first. Change-point fit on band-limited RMS level;
motor on and grab good to ±10–30 ms, motor off less (≈50 ms fade).

| | Straight in | Motor ramped first |
|---|---|---|
| Motor on | 1.526 s | 1.460 s |
| Card grabbed | 1.679 s | 2.165 s |
| Motor off | 2.840 s | 3.319 s |
| Free run (on → grab) | 0.153 s | 0.705 s |
| **Pull-through (grab → off)** | **1.161 s** | **1.154 s** |

- The pull-through is constant (≈1.155 s); the free run depends on the hand.
- The grab: level steps up by 6.1 / 4.4 dB; motor hum falls from ≈300 Hz to
  ≈253 Hz within ≈150 ms and stays there; a whine near 5.6 kHz (plus
  2.8–3 kHz) appears and lasts until shortly before the motor stops. The
  motor reaches free-running speed ≈130 ms after starting.
- Clicks 0.25 s and 0.55 s before the motor start are handling (not a fixed
  delay).

## How the hardware paces a pass

- ROM per pass: read 246 `CRD.RD`, write 248 `CRD.WR`, refused card (wrong
  partition) 261 `CRD.RD`, 256 of them in the run-out loop at `16F0`. Longest
  ROM gap between them: read 31, write 48, refused 39 instructions. So the
  real read byte period lies between 31 and ≈67 instructions (2.2–4.71 ms at
  14,219/s); 67 if data starts right at the grab. The lead-in (grab → first
  data) can't be told from audio.
- **HOLD stalls the CPU.** The TMC0594 sets the HOLD bit on EXT, which "blocks
  address increment, so the same instruction is sent to CPU until HOLD bit is
  cleared", during `CRD_READ`/`CRD_WRITE` when it "needs more time" (Sladký,
  pp. 7, 20–21; US 4,006,455). The ROM agrees: no status check between bytes,
  and the run-out loop at `16F0` is only `CRD.RD`, `INC KR`, `TST KR[12]`,
  `JC` — unstalled its 256 passes take 72 ms. So the stall is in `CRD.RD`, not
  `CRD.IN`.
- `TST.BUSY` at `16BE` probably asks the chip: the chip has a KR pin (Sladký,
  p. 2) and the patent describes a BUSY signal (inference).
- **Reading is self-clocking**: per channel a "ones" and a "zeros" track,
  one transition per bit on exactly one of them (US 4,006,455). The read rate
  follows the motor.
- **Write timing is probably clock-derived**: nominal card speed 2.3 in/s set
  by R11; the calculator works from 2.0 to 2.5 in/s, above that "the write
  length exceeds the usable length of the card"
  (http://www.datamath.org/Chips/TMC0594.htm). The sources give no write bit
  rate (inference).
- A logic analyser on the printer connector (EXT, IRG, IDLE, both clock
  phases) at ≈57 kB/s (Sladký, p. 5) would show every stall directly.

The flux pattern on a card, and a plan to recover hard-to-read cards:
[Card-Recovery.md](Card-Recovery.md).
