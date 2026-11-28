# PC-100 printer

Interface and opcodes, busy times and dot timing (measured), the printer interrupt.

- How long is a printed line in instruction cycles? → `PC-100-Timing.md`
- Which printer opcodes does the ROM use? → `PC-100-Interface.md`
- How does the printer interrupt work? → `Printer-Interrupt.md`

## Documents

<!-- files:begin -->
| File | Model | Status | KB | What it answers |
|---|---|---|---|---|
| [PC-100-Interface.md](PC-100-Interface.md) | all | cited | 2 | The connector and bus, the printer opcodes the ROM uses, how a line is built and printed, buttons and TRACE, and the character set. |
| [PC-100-Timing.md](PC-100-Timing.md) | 59+58C | measured | 6 | Line and feed busy times in instruction cycles, the clock-locked printer, dot timing inside a line, darkness, and the measured head's dead elements. |
| [Printer-Interrupt.md](Printer-Interrupt.md) | all | draft | 7 | Why an invalid nibble at a register boundary stops the PC-100 mid-line, and the rules for using it in a program. |
<!-- files:end -->
