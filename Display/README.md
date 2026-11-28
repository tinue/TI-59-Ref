# The LED display

Multiplexing, glyphs, leading-zero suppression, the C indicator, afterglow.

- Which B nibble makes a degree sign? → `Display.md`
- How long do the LEDs glow after a strobe? → `LED-Afterglow.md`

## Documents

<!-- files:begin -->
| File | Model | Status | KB | What it answers |
|---|---|---|---|---|
| [Display.md](Display.md) | all | draft | 3 | How the 12-digit LED display is multiplexed in IDLE, which nibbles of A and B make each glyph, leading-zero suppression, the C indicator, and the A×B decode table. |
| [LED-Afterglow.md](LED-Afterglow.md) | all | draft | 16 | How the LEDs are lit in IDLE, how long they glow, and what an emulator has to reproduce to look like the real display. |
<!-- files:end -->
