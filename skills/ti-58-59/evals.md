# Skill evals

Questions a user might ask, with the document that must answer them. After a larger change, ask each question in a fresh
session with the skill installed and check that the agent reaches the document without reading anything big.
`tools/check.py` verifies that every path below exists.

| # | Question | Expected document |
|---|---|---|
| 1 | Where does the TI-58C get its clock from? | `Machines/Clocks.md` |
| 2 | Which ROM chips does a TI-59 have, and which addresses does each hold? | `Machines/Family-Overview.md` |
| 3 | Why does a TI-59 blink twice as slow when it sits on the PC-100C? | `Keyboard/Keyboard-Matrix.md` |
| 4 | How long does the error blink take on a real TI-58C? | `Measurements/Timing-Measurements.md` |
| 5 | How many instruction cycles is the printer busy after `PRT.GO`? | `Printer/PC-100-Timing.md` |
| 6 | In which order does the PC-100 fire the dot columns of a row? | `Printer/PC-100-Timing.md` |
| 7 | What is at address 0000 of a Solid State Software module? | `Modules/Solid-State-Modules.md` |
| 8 | What does PRG SOURCE = 8 mean? | `Modules/Solid-State-Modules.md` |
| 9 | What does `KR` contain after `KEY ... ALL` finds a key? | `Keyboard/Keyboard-Matrix.md` |
| 10 | How does a computed jump (PREG) work? | `CPU/TMC0501-Registers.md` |
| 11 | Which digits does the `.MANT` field mask select? | `CPU/TMC0501-ALU.md` |
| 12 | What are E000–E003 on the TI-58C? | `Memory/Memory-Map.md` |
| 13 | How many bytes does one card pass read, and how long does it take? | `Card-Reader/Card-Read-Timing.md` |
| 14 | What voltages does the TI-59 run on, and what is the keyboard connector pinout? | `Machines/Service-Manual-Facts.md` |
| 15 | What is HIR? | `Programming/HIR.md` |
| 16 | How do I make a TI-58C measurement comparable with the emulator? | `Measurements/Methods-and-Units.md` |
| 17 | Why does an invalid nibble stop the printer mid-line? | `Printer/Printer-Interrupt.md` |
| 18 | What is a TMC0569, and which calculator uses it? | `Machines/TMS0500-Chips.md` |
| 19 | Which pin of the TMC0598 selects the bank? | `Machines/TMS0500-Pinouts.md` |
| 20 | What is sent on EXT in state times S3–S12? | `CPU/TMS0500-Bus.md` |
| 21 | Which ROM code does the Allianz 2 module have? | `Machines/TMS0500-Chips.md` |
