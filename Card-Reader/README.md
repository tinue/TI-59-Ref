# Magnetic card reader (TI-59)

Read/write passes, bank format, timing, the flux pattern on a card.

- How many bytes does one pass read? → `Card-Reader.md`
- How long does a real card pass take? → `Card-Read-Timing.md`
- How could hard-to-read cards be recovered? → `Card-Recovery.md`

## Documents

<!-- files:begin -->
| File | Model | Status | KB | What it answers |
|---|---|---|---|---|
| [Card-Read-Timing.md](Card-Read-Timing.md) | 59 | measured | 3 | How long a real card pass takes (audio of a TI-59), the ROM's reads per pass, and how the TMC0594 paces the CPU (HOLD). |
| [Card-Reader.md](Card-Reader.md) | 59 | draft | 3 | How the TI-59 reads and writes a card bank (the ROM's commands, the card switch, 246 bytes per pass) and the bank format. |
| [Card-Recovery.md](Card-Recovery.md) | 59 | draft | 29 | The card read signal chain, the ROM's checksum, what a ferrofluid image of a card shows, and a plan for a non-invasive Pico capture rig to recover hard-to-read cards. |
<!-- files:end -->
