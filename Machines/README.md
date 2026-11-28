# The models

The three models, their chips and clocks, the service manual's electrical facts, and interfacing ideas.

- Which chips are in a TI-58C, and how does its ROM differ? → `Family-Overview.md`
- What clock does a TI-59 run at, and why does every TI-58C differ? → `Clocks.md`
- Voltages, connector pinouts, card reader circuit, bus timing → `Service-Manual-Facts.md`
- Every TMS0500 chip ID, what it is and where it is used; module ROM codes → `TMS0500-Chips.md`
- Pin by pin, the TMC0501E, DSCOM, BROM/CROM, TMC0598, TMC0594, TMC0590, TMC0250, TP0240 → `TMS0500-Pinouts.md`

Measured timing of whole programs is in `../Measurements/`.

## Documents

<!-- files:begin -->
| File | Model | Status | KB | What it answers |
|---|---|---|---|---|
| [Clocks.md](Clocks.md) | all | measured | 7 | Clock source and rate of each model (resonator, the TI-58C's DSCOM oscillator), idle divide, per-unit rates, stability. |
| [Family-Overview.md](Family-Overview.md) | all | emulator-verified | 4 | The three models, their chips, ROM images, RAM sizes, peripherals and the differences between them. |
| [Pico-Interfacing.md](Pico-Interfacing.md) | 59 | draft | 8 | Whether the emulator core can run on a Raspberry Pi Pico and drive a real TI-59's keyboard, display and card reader, and what the interface electronics need. |
| [Service-Manual-Facts.md](Service-Manual-Facts.md) | 59+58 | cited | 3 | Voltages, clock tolerance, keyboard and display connectors, card reader circuit, bus timing and board revisions from the TI service manual. |
| [TMS0500-Chips.md](TMS0500-Chips.md) | all | cited | 12 | Every chip of TI's TMS0500 family (SR-50 to TI-5230) with type, year, models and role, the chips of the TI-58/58C/59 and PC-100 in detail (markings, revisions, ROM images), and the known Solid State Software modules with their ROM codes. |
| [TMS0500-Pinouts.md](TMS0500-Pinouts.md) | all | cited | 8 | Pin by pin, the chips of the TI-58/58C/59 and the PC-100 printer: TMC0501E, TMC0580 DSCOM, TMC0560 BROM / TMC0540 CROM, TMC0598, TMC0594, TMC0590, TMC0250, TP0240; and their supply voltages. |
<!-- files:end -->
