# The models

The three models, their chips and clocks, the service manual's electrical facts, and interfacing ideas.

- Which chips are in a TI-58C, and how does its ROM differ? → `Family-Overview.md`
- What clock does a TI-59 run at, and why does every TI-58C differ? → `Clocks.md`
- Voltages, connector pinouts, card reader circuit, bus timing → `Service-Manual-Facts.md`

Measured timing of whole programs is in `../Measurements/`.

## Documents

<!-- files:begin -->
| File | Model | Status | KB | What it answers |
|---|---|---|---|---|
| [Clocks.md](Clocks.md) | all | measured | 7 | Clock source and rate of each model (resonator, the TI-58C's DSCOM oscillator), idle divide, per-unit rates, stability. |
| [Family-Overview.md](Family-Overview.md) | all | emulator-verified | 4 | The three models, their chips, ROM images, RAM sizes, peripherals and the differences between them. |
| [Pico-Interfacing.md](Pico-Interfacing.md) | 59 | draft | 8 | Whether the emulator core can run on a Raspberry Pi Pico and drive a real TI-59's keyboard, display and card reader, and what the interface electronics need. |
| [Service-Manual-Facts.md](Service-Manual-Facts.md) | 59+58 | cited | 3 | Voltages, clock tolerance, keyboard and display connectors, card reader circuit, bus timing and board revisions from the TI service manual. |
<!-- files:end -->
