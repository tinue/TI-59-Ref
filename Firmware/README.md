# Firmware behaviour

What the ROM does, where it matters for the hardware. The full firmware description is the annotated listings and ROM guides in TI-59-ROM (`disasm/`).

- What does the ROM do during the error blink? → `Error-Blink-Loop.md`

Most firmware knowledge lives in TI-59-ROM `disasm/TI59-ROM-Guide.md` and `TI58C-ROM-Guide.md`, not here.

## Documents

<!-- files:begin -->
| File | Model | Status | KB | What it answers |
|---|---|---|---|---|
| [Error-Blink-Loop.md](Error-Blink-Loop.md) | 59+58C | draft | 9 | How the ROM blinks the display after an error on the TI-59 and TI-58C: the IDLE and RUN phases, the inner idle loop, and the differences between the two ROMs. |
<!-- files:end -->
