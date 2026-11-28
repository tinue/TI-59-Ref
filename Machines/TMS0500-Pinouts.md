# TMS0500 Chip Pinouts (TI-58/58C/59 and PC-100)

Summary: Pin by pin, the chips of the TI-58/58C/59 and the PC-100 printer: TMC0501E, TMC0580 DSCOM, TMC0560 BROM / TMC0540 CROM, TMC0598, TMC0594, TMC0590, TMC0250, TP0240; and their supply voltages.
Scope: TI-59, TI-58, TI-58C
Sources: DM-TMC0501E, DM-TMC0580, DM-TMC0560, DM-TMC0540, DM-TMC0598, DM-TMC0594, DM-TMC0590, DM-TMC0250, DM-TP0240
Status: cited

From the Datamath chip pages (read 2026-11-28). The chips and their roles: [TMS0500-Chips.md](TMS0500-Chips.md); what
the signals carry: [../CPU/TMS0500-Bus.md](../CPU/TMS0500-Bus.md). Signal names: "SCOM interface D0–D3" is the 4-bit
I/O bus (I/O 1, 2, 4, 8); "instruction words" is IRG; "external access" is EXT; "calculating status" is IDLE; clock
inputs 1/2 are PHI1/PHI2.

## Supply

| Chip | VSS | VDD | VGG | Other | PHI1/PHI2 |
|---|---|---|---|---|---|
| TMC0501E, TMC0580, TMC0560, TMC0540 | 0 V | −9.5 … −10.5 V (typ −10.0) | −15.3 … −16.3 V (typ −15.8) | | typ 225, max 230 kHz, opposite phases |
| TMC0598 | 0 V | −9.5 … −10.5 V | — (single supply) | | 225 / 230 kHz |
| TMC0594 | 0 V | −10.0 V | −15.8 V | VB −3.3 … −4.3 V (typ −3.75) | 225 / 230 kHz |
| TMC0590 | 0 V | −10.0 V | — | VDD2 −3.75 V retention, −5.0 V active | 225 / 230 kHz |
| TP0240 | 0 V | — | −15.8 V | VBAT −3.75 V | 227.5 kHz ± 1% (TI-59), 192 kHz (TI-58); ÷ 4 idle |
| TMC0250 (printer) | +9.2 … +10.6 V | 0 V | −6.4 … −7.2 V | | 50 / 250 / 300 kHz min/typ/max |

The printer chip's levels are shifted (VSS +10 V, VDD 0 V); compare [Service-Manual-Facts.md](Service-Manual-Facts.md).

## TMC0501E Enhanced Arithmetic Chip (28-pin SDIP / DIP)

| Pin | I/O | Function | Pin | I/O | Function |
|---|---|---|---|---|---|
| 1 | O | Segment DP | 28 | O | Segment G |
| 2 | O | Segment B | 27 | V | VGG |
| 3 | O | Segment A | 26 | V | VDD |
| 4 | O | Segment F | 25 | IO | I/O bus D0 |
| 5 | O | Segment C | 24 | IO | I/O bus D1 |
| 6 | O | Segment D | 23 | IO | I/O bus D2 |
| 7 | O | Segment E | 22 | IO | I/O bus D3 |
| 8 | I | Key input KT | 21 | I | IRG (instruction words) |
| 9 | I | Key input KS | 20 | O | IDLE (calculating status) |
| 10 | I | Key input KR | 19 | O | EXT (external access) |
| 11 | I | Key input KQ | 18 | I | PHI2 |
| 12 | I | Key input KP | 17 | I | PHI1 |
| 13 | I | Key input KO | 16 | V | VSS (common) |
| 14 | I | Key input KN | 15 | O | Segment H (mantissa minus sign and the "computing" C) |

The TMC0501E (ES) comes in a 0.4" 28-pin SPDIP, the revision E in a 0.6" 28-pin DIP. The display is common cathode:
segments straight from the TMC0501E, digits through SN27882 drivers from the DSCOM.

## TMC0580 DSCOM (28-pin SPDIP): TMC0582/0583, CD2400/CD2401

| Pin | I/O | Function | Pin | I/O | Function |
|---|---|---|---|---|---|
| 1 | O | Digit 15 | 28 | O | Digit 14 |
| 2 | V | VGG | 27 | O | Digit 13 (OVER) |
| 3 | V | VDD | 26 | O | Digit 12 (M-MSD) |
| 4 | IO | I/O bus D0 | 25 | O | Digit 11 |
| 5 | IO | I/O bus D1 | 24 | O | Digit 10 |
| 6 | IO | I/O bus D2 | 23 | O | Digit 9 |
| 7 | IO | I/O bus D3 | 22 | O | Digit 8 |
| 8 | O | IRG (instruction words) | 21 | O | Digit 7 |
| 9 | I | IDLE | 20 | O | Digit 6 |
| 10 | I | EXT | 19 | O | Digit 5 |
| 11 | I | PHI2 | 18 | O | Digit 4 |
| 12 | I | PHI1 | 17 | O | Digit 3 (M-LSD) |
| 13 | V | VSS | 16 | O | Digit 2 (E-MSD) |
| 14 | XO | Oscillator (CLK) **or** digit 0 | 15 | O | Digit 1 (E-LSD) |

Pin 14 is a bond-out option: CLK (the internal two-phase oscillator, used in the SR-51-II) or D0. A 30-pin version
with both was designed but never found. Oscillator options on CLK: a resistor to VGG (internal capacitor; 120 kΩ ≈
120–150 kHz in the SR-51-II), a resistor to VGG plus a capacitor to VSS (5.49 kΩ + 100 pF ≈ 165–180 kHz in the
TI-5230), or a PZT resonator to VSS. On the TI-58C pin 14 is measured to carry the oscillator
([Clocks.md](Clocks.md)).

## TMC0560 BROM and TMC0540 CROM (8-pin DIP)

The two have the same pinout, but the CROM's EXT is bidirectional (it answers on EXT) and its IRG pin is an input
(it listens to the instructions).

| Pin | Function | Pin | Function |
|---|---|---|---|
| 1 | VGG | 8 | VSS |
| 2 | VDD | 7 | PHI1 |
| 3 | IRG (BROM: out; CROM: in) | 6 | PHI2 |
| 4 | IDLE (in) | 5 | EXT (BROM: in; CROM: in/out) |

The TMC0573 (TI-58C BROM 6) has this pinout; its PHI pins 6/7 carry the same PHI as printer-connector pin 4.

## TMC0598 Multi-Register Chip (16-pin DIP)

| Pin | I/O | Function | Pin | I/O | Function |
|---|---|---|---|---|---|
| 1 | V | VDD | 16 | I | EXT |
| 2 | I | IDLE | 15 | I | CS (not connected) |
| 3 | I | PHI1 | 14 | I | SAMP (not connected) |
| 4 | I | PHI2 | 13 | O | IRG (Datamath: output) |
| 5 | IO | I/O bus D0 | 12 | I | Bank select 1 (VSS or open) |
| 6 | IO | I/O bus D1 | 11 | I | Bank select 0 (VSS or open) |
| 7 | IO | I/O bus D2 | 10 | IO | I/O bus D3 |
| 8 | V | VSS | 9 | V | VDD |

Bank select in a two-by-two piggyback stack: stack 1 top = bank 0 (ADD0 and ADD1 open), stack 1 bottom = bank 1 (ADD0
to VSS), stack 2 top = bank 2 (ADD1 to VSS), stack 2 bottom = bank 3 (both to VSS); CS stays open.

## TMC0594 Magnetic I/O (22-pin DIP, TI-59)

| Pin | I/O | Function | Pin | I/O | Function |
|---|---|---|---|---|---|
| 1 | A | Write track 2 | 22 | A | Write track 3 |
| 2 | A | Read track 2 | 21 | A | Read track 3 |
| 3 | A | Write track 1 | 20 | A | Write track 4 |
| 4 | A | Read track 1 | 19 | I | Read track 4 |
| 5 | V | VSS | 18 | V | Reference voltage |
| 6 | O | IRG | 17 | V | VSS |
| 7 | I | IDLE | 16 | I | EXT |
| 8 | O | Keyboard emulation | 15 | I | PHI2 |
| 9 | O | Motor on/off | 14 | I | PHI1 |
| 10 | I | Card sensing input | 13 | V | VDD |
| 11 | O | Lamp (not connected) | 12 | V | VGG |

Card speed 2.3 in/s nominal; below 2.0 the head gives too little voltage, above 2.5 a write is longer than the card.

## TMC0590 Continuous Memory Interface (28-pin SPDIP, TI-58C: TMC0591)

| Pin | I/O | Function | Pin | I/O | Function |
|---|---|---|---|---|---|
| 1 | V | VDD | 28 | O | SRAM A8 |
| 2 | I | IRG | 27 | O | SRAM A9 |
| 3 | I | IDLE | 26 | O | SRAM A6 |
| 4 | IO | I/O bus D0 | 25 | O | SRAM A0 |
| 5 | IO | I/O bus D1 | 24 | O | SRAM A1 |
| 6 | IO | I/O bus D2 | 23 | O | SRAM A2 |
| 7 | IO | I/O bus D3 | 22 | O | SRAM A3 |
| 8 | I | PHI2 | 21 | O | SRAM A4 |
| 9 | I | PHI1 | 20 | O | SRAM A5 |
| 10 | IO | SRAM I/O3 | 19 | O | SRAM /OE |
| 11 | IO | SRAM I/O2 | 18 | O | SRAM /CE |
| 12 | IO | SRAM I/O1 | 17 | O | SRAM A7 |
| 13 | IO | SRAM I/O0 | 16 | V | VDD2 |
| 14 | O | SRAM /WE | 15 | V | VSS |

## TMC0250 Printer/Display Chip (40-pin DIP; PC-100: TMC0251)

| Pin | Function | Pin | Function |
|---|---|---|---|
| 1–20 | Digit (character) drivers 1 (LSD) … 20 (MSD) | 40 | VGG (−7 V) |
| 21 | VSS (+10 V) | 39 | VDD (0 V) |
| 22 | Column driver 1 (right) | 38 | PHI1 |
| 23–25 | Column drivers 2–4 | 37 | PHI2 |
| 26 | Column driver 5 (left) | 36 | BUSY (to the calculator) |
| 27 | IRG B0–B5 (TMS0200 mode) / n.c. | 35 | Function data (EXT) |
| 28 | Stepper /B | 34 | IDLE |
| 29 | Stepper B / IN B | 33 | PFS, program format select |
| 30 | Stepper A / CLK | 32 | IRG B6–B12 (TMS0200 mode) / B0–B12 (TMS0500 mode) |
| 31 | Stepper /A | | |

PFS open = TMS0200 mode (IRG split over two pins), PFS at VDD = TMS0500 mode (all 13 bits on one IRG pin). The
printhead (EPN3100) has 100 heaters, 20 characters × 5 columns; a four-phase stepper moves the paper 7 steps per
character row.

## TP0240 Clock Generator (8-pin DIP)

| Pin | Function | Pin | Function |
|---|---|---|---|
| 1 | /IDLE (calculating status) in | 8 | VGG |
| 2 | VBAT | 7 | Clock output (PHI) |
| 3 | PZT resonator 1 | 6 | Clock output (PHI) |
| 4 | PZT resonator 2 | 5 | VSS |

Datamath labels both 6 and 7 "Clock Output 2"; one of them is PHI1.
