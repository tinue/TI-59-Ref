# Service Manual Facts

Summary: Voltages, clock tolerance, keyboard and display connectors, card reader circuit, bus timing and board revisions from the TI service manual.
Scope: TI-59, TI-58 (the service manual covers both)
Sources: SM-5859 pp.3-24, 44-49
Status: cited

*TI Programmable 58/59 Service Manual* [S:SM-5859], 70 pages.

- **Voltages (p. 3).** PMOS logic, all signals negative against `Vss` = 0 V:
  `-VBatt` −3.3 to −4.5 V, `Vdd` −9.5 to −10.5 V (40 mA max), `Vgg` −15.3 to
  −16.3 V (18 mA max). Scope photos (pp. 44–45) show the traces several
  divisions below 0 at 5 V/div.
- **Clock tolerance (pp. 4–5).** PHI1/PHI2 227.5 kHz ±1%: active
  225.2–229.8 kHz, idle 56.3–57.5 kHz.
- **Keyboard (pp. 7–8, Fig. 3).** No silicon: metal domes short one D line to
  one K line. 14-pin connector: rows D1–D9 on pins 14, 6, 3, 9, 8, 11, 12, 2,
  5; columns KD/KP/KQ/KS/KT on pins 1, 4, 7, 10, 13. A diode CR5 on the KP
  column (likely the printer-detect line). The manual's five K-line names
  differ from the KN…KT naming used elsewhere; reconcile on the connector.
- **Display (pp. 9–10, Fig. 4).** 12-digit multiplexed 7-segment: 9 segment
  lines (SA–SH + DPT) straight from the ALU chip, 12 digit lines (L1–L12)
  through a digit-driver stage; pin 21 carries a combined A+D+E+F segment for
  digit 12's calc-mode indicator. No LED Vf/current or polarity given.
- **Card reader (pp. 11–14, Figs. 5–6).** The TMC0594 talks to the ALU chip
  over IDLE, EXT and IRG (p. 7). Read: LM324 (U10) per track, 825 kΩ feedback,
  ≈500× gain; head signal 3–4 mV peak, alternating polarity, "the frequency of
  the pulses varies depending upon the particular program" (p. 11). Outputs
  READ1–READ4 on U10 pins 1, 7, 8, 14 go straight into the TMC0594 (no
  separate comparator). Write: tri-state buffers, ±1.5 V square wave around
  -VBatt through 1210 Ω / 33 µF per track (R11/R13/R10/R8). Motor:
  discrete constant-voltage drive (Q1 TIS93, Q2 SKA3136), 2.3 in/s nominal,
  2.0–2.5 functional. Card-sense switch between D10 (via CR6, TI-59 only) and
  KR (U1 pin 10); card-position switch between C.S.I. (U9 pin 10) and -Vdd;
  both normally closed.
- **Bus timing (pp. 15–22, printer section).** 16 state times S0–S15 per
  ≈70 µs instruction; IRG carries the 16-bit instruction LSB first from S3,
  EXT serial data LSB first from S3 to S9; IDLE's falling edge marks state-time
  sync (Fig. 8). The same bus serves card reader, module and printer.
- **Board revisions (pp. 23–24).** At least 7 "dash" revisions with component
  differences; layouts on pp. 47–49 (Dash 1–3, 4–6, 7).
