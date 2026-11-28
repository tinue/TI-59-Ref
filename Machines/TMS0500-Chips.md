# TMS0500 Chip Family: Every Chip ID

Summary: Every chip of TI's TMS0500 family (SR-50 to TI-5230) with type, year, models and role, the chips of the TI-58/58C/59 and PC-100 in detail (markings, revisions, ROM images), and the known Solid State Software modules with their ROM codes.
Scope: TI-59, TI-58, TI-58C (and the other TMS0500 calculators for reference)
Sources: DM-ICLIST, DM-TMS0500, DM-TMC0501E, DM-TMC0580, DM-TMC0560, DM-TMC0540, DM-TMC0590, DM-TMC0594, DM-TMC0598, DM-TMC0250, DM-TP0240, DM-MODULES
Status: cited

All facts on this page are from the Datamath Calculator Museum's chip pages (read 2026-11-28). Pinouts:
[TMS0500-Pinouts.md](TMS0500-Pinouts.md). Bus protocol between the chips: [../CPU/TMS0500-Bus.md](../CPU/TMS0500-Bus.md).
TI used TMS (standard) or TMC (custom) prefixes; Datamath's tables, and this page, use TMC.

## Chip types

| Type | Meaning | Capacity |
|---|---|---|
| ARITH | Arithmetic chip (TMC0501, enhanced TMC0501E): register processor, 5 registers A–E × 16 digits, segment decoder/drivers, 7 key inputs | 320 bits of registers; 13-bit ROM addressing (8 K × 13) |
| SCOM | Scanning and read-only memory: instructions, constants, digit scanning | 1 K × 13 instructions, 16 constants × 16 digits, 2 registers (F, G), 16 digit outputs |
| DSCOM | Double SCOM (TMC0580 type) | 2.5 K × 13 instructions, 32 constants × 16 digits, 8 registers × 16 digits, 16 digit outputs; optional clock oscillator |
| BROM | Bare ROM (TMC0560 type), 8-pin | 1 K × 13 instructions, no scanning |
| CROM | Customer ROM (TMC0540 type), 8-pin, the Solid State Software module | 5,000 × 8 bits of keycodes, own 4-digit BCD address counter |
| PRAM | Program RAM, multi-register chip (TMC0599, TMC0598 with a single supply) | 240 × 8 bits = 240 steps or 30 registers of 16 digits |
| MAGNETIC I/O | Card reader interface (TMC0594/0595/0596) | four channels |
| CONTINUOUS MEMORY I/O | TMC0590 type: interface to a 1 K × 4 CMOS SRAM with battery backup | |
| PCHIP | Printer/display chip from the TMS0200 family (TMC0250 type) | 20 characters × 5 columns, stepper motor |

ROM chips have mask-programmed chip selects: up to 8 SCOM/DSCOM/BROM chips share the 8 K address space, and the chip
answering CS0 holds address 0 (the power-on start) [S:DM-TMC0580].

## Every chip ID

| Chip | Year | Type | Calculators | Notes |
|---|---|---|---|---|
| TMC0501 | 1974 | ARITH | SR-50(A), SR-51(A), SR-51-II, SR-52, SR-56, SR-60, TI-5230 | 10 + 2 digits |
| TMC0501E | 1979 | Enhanced ARITH | SR-60A, TI-58, TI-58C, TI-59 | optimized for AOS |
| TMC0521 | 1974 | SCOM 1 | SR-50, SR-50A | basic system TMC0501 + TMC0521 |
| TMC0522 | 1974 | SCOM 1 | SR-51, SR-51A | statistics, conversion constants |
| TMC0523 | 1974 | SCOM 2 | SR-51, SR-51A | |
| TMC0524 | 1975 | SCOM 1 | SR-52 | |
| TMC0526 | 1976 | SCOM 1 | SR-60 | |
| TMC0531 | 1976 | SCOM 1 | SR-50A | TMC0530 type: internal clock generator, not used |
| TMC0532 | 1976 | SCOM 1 | SR-51A | internal clock generator, not used |
| TMC0533 | 1976 | SCOM 2 | SR-51A | |
| TMC0534 | 1976 | SCOM 1 | SR-52A | internal clock generator used |
| TMC0536 | 1976 | SCOM 1 | SR-60 | internal clock generator, not used |
| TMC0537 | 1976 | SCOM 1 | SR-56 | statistics, programmability |
| TMC0538 | 1976 | SCOM 2 | SR-56 | |
| TMC0540 | 1977 | CROM | TI-58(C), TI-59 | customer modules (ROM codes ZA55xx, CD56xx, CD57xx) |
| TMC0541–TMC0555 | 1977 | CROM | TI-58(C), TI-59 | TI's standard modules, see below |
| TMC0561 | 1975 | BROM 3 | PC-100, PC-100A, PC-100B | expansion for the SR-52 (and SR-51) |
| TMC0562 | 1975 | BROM 2 | SR-52, SR-52A | two chips piggyback in the SR-52 |
| TMC0563 | 1975 | BROM 4 | SR-52, SR-52A | |
| TMC0564–TMC0568 | 1975 | BROM 2–6 | SR-60 | |
| TMC0569 | 1975 | BROM 3 | PC-100, PC-100A, PC-100B | expansion for the SR-56 |
| TMC0570 | 1975 | BROM 6 | SR-60 | replaces TMC0568 in the upgraded SR-60 (> 1920 steps, ≤ 5760) |
| **TMC0571** | 1977 | BROM 6 | **TI-58, TI-59** | with TMC0582 + TMC0583 |
| TMC0572 | 1978 | BROM 6 | TI-5230 | with TMC0587 + TMC0588 |
| **TMC0573** | 1979 | BROM 6 | **TI-58C** | with CD2400 + CD2401 |
| **TMC0580 / CD2400** | 1979 | DSCOM 1 | **TI-58C** | instead of TMC0582 |
| **TMC0580 / CD2401** | 1979 | DSCOM 2 | **TI-58C** | instead of TMC0583 |
| TMC0581 | 1976 | DSCOM | SR-51-II | combines TMC0522 + TMC0523; the only known design using the DSCOM's clock generator |
| **TMC0582** | 1977 | DSCOM 1 | **TI-58, TI-59**, SR-60(A) | 2 DSCOM + BROM = 6 K × 13 instructions |
| **TMC0583** | 1977 | DSCOM 2 | **TI-58, TI-59**, SR-60(A) | |
| TMC0584–TMC0586 | 1977 | DSCOM 1–3 | SR-60A, SR-60 replacement PCB | the only design with three DSCOMs |
| TMC0587, TMC0588 | 1978 | DSCOM 1, 2 | TI-5230 | |
| **TMC0591** | 1979 | Continuous memory I/O | **TI-58C** | TMC0590 type; interface to the CMOS SRAM |
| **TMC0594** | 1977 | Magnetic I/O | **TI-59** | formerly TMC0595 rev E |
| TMC0595 | 1975 | Magnetic I/O | SR-52 | |
| TMC0596 | 1976 | Magnetic I/O | SR-60, SR-60A | |
| **TMC0598** | 1977 | PRAM | **TI-58 (2), TI-59 (4)**, TI-5230 (7) | formerly TMC0599 rev E; single supply |
| TMC0599 | 1975 | PRAM | SR-52 (2), SR-56 (1), SR-60A (13) | |
| **TMC0251** | | PCHIP | **PC-100, PC-100A, PC-100B, PC-100C** | TMC0250 type, thermal printer |
| TMC0253 | | PCHIP | SR-60, SR-60A | TMC0250 type driving a 20-character LED dot-matrix display |
| TMC0254 | | PCHIP | SR-60, SR-60A | thermal printer |
| TMC0255 | | PCHIP | TI-5230 | thermal printer |
| **TP0240** (TP0300, TP0301, TP0301A, TP0335) | 1977 | clock generator | **TI-58, TI-59** | CMOS, resonator, ÷ 4 on /IDLE |
| SN97211 | | clock generator | SR-52 | bipolar, 384 kHz resonator ÷ 2 = 192 kHz; buffer TP0190N (a CD4011A) |
| SN97227 | | oscillator | SR-50A | with a TP4011 buffer |
| SN27882 | | digit driver | TI-58, TI-59 | between the DSCOM digit outputs and the LED commons |

## The chips of the TI-58, TI-58C and TI-59

| Model | ARITH | ROM | RAM | Other |
|---|---|---|---|---|
| TI-59 | TMC0501E | TMC0582 + TMC0583 + TMC0571 | 4 × TMC0598 (960 steps / 120 registers) | TMC0594 card reader, TP0240-family clock (455 kHz) |
| TI-58 | TMC0501E | same as TI-59 | 2 × TMC0598 (480 steps / 60 registers) | TP0240-family clock (384 kHz); a diode D7–KR identifies the TI-58 |
| TI-58C | TMC0501E | CD2400 + CD2401 (TMC0580) + TMC0573 | 1 K × 4 CMOS SRAM behind a TMC0591 | first design RCA SRAM (probably MW5114, 18-pin); second design Toshiba TC5047AP or NEC µPD445L (20-pin) |

The TI-59 board holds nine PMOS chips: TMC0501E, TMC0582, TMC0583, TMC0571, TMC0594, 4 × TMC0598 [S:DM-TMC0598].
The TMC0598s stack two by two piggyback; one of the two address pins is cut per chip to select banks 0–3.

Program steps and data registers per model [S:DM-TMC0598]: TI-58 0–480 steps / 60–0 registers; TI-59 160–960 steps /
100–0 registers.

**Clocks** [S:DM-TP0240]: TI-59 455 kHz ± 1% resonator → PHI 227.5 kHz calculating, 56.875 kHz idle (÷ 8); TI-58
384 kHz → 192 / 48 kHz. 20% downtime. The TP0240 needed 33 pF + 68 pF + 10 MΩ outside; the TP0300 one 68 pF + 10 MΩ;
TP0301 33 pF + 10 MΩ; TP0301A only 10 MΩ; TP0335 nothing. Measured rates and the TI-58C's oscillator:
[Clocks.md](Clocks.md).

**TI-58C memory supply** [S:DM-TMC0590]: the SRAM's VDD is tied to the PMOS VSS (battery +); its GND gets an extra
−5 V supply while on, and while off a germanium diode connects it to battery − (−3.75 V) for data retention. A 470 µF
capacitor across the battery keeps the memory for a few minutes while the pack is changed.

| Node | Voltage | PMOS | CMOS SRAM |
|---|---|---|---|
| Battery + | 0 V | VSS | VDD |
| Battery − | −3.75 V | | GND (retention) |
| VDD2 | −5.0 V | | GND (active) |
| VDD | −10.0 V | VDD | |
| VGG | −15.8 V | VGG | |

### Dumped units and revisions

The ROM images in TI-59-ROM come from these chips (Datamath's recorder, 2023):

| Chip | Markings | From |
|---|---|---|
| TMC0582 | TMC0582NL IB7910 | TI-59 ATA1979 |
| TMC0583 | TMC0583NL DBS7910 SINGAPORE | TI-59 ATA1979 |
| TMC0571 rev B | TMC0571NL BP7849 D0571B SINGAPORE | TI-59 ATA1979 |
| CD2400 | TMC0580NL CD2400 CS8022 SINGAPORE | TI-58C ATA2980 |
| CD2401 | TMC0580NL CD2401 CS8018K SINGAPORE | TI-58C ATA2980 |
| TMC0573 | TMC0573NL P8018K W0573 SINGAPORE | TI-58C ATA2980 |
| TMC0561 rev B | TMC0561NL BA7604 0561 | PC-100 LTA1776 |
| TMC0569 | TMC0569NL A7603 0569 | PC-100 LTA1776 |

Prototype history (TI's internal name for the TI-59 was "SR-52 II"):

| Chip | First prototype | Note |
|---|---|---|
| TMC0582, TMC0583 | December 1976 | initial design |
| TMC0582/0583 rev A | January 1977 | "card protecting, etc." |
| TMC0582/0583 rev B | March 1977 | |
| TMC0571 | December 1976 | "added capability" |
| TMC0571 rev A / rev B | January / March 1977 | |
| TMC0598 | November 1976 | formerly TMC0599 rev E |
| TMC0594 | October 1976 | formerly TMC0595 rev E |

## Solid State Software modules

Each module is one TMC0540-type CROM. TI's standard modules carry their own chip number; customer modules are marked
TMC0540 with a ROM code ZA55xx, later CD56xx/CD57xx [S:DM-TMC0540] [S:DM-MODULES]. Layout and commands:
[../Modules/Solid-State-Modules.md](../Modules/Solid-State-Modules.md).

| Module | Chip | Title | Dumped (TI-59-ROM / Datamath) |
|---|---|---|---|
| -1- | TMC0541 (ASP7749) | Master Library (25 programs; free with the calculator) | yes |
| -2- | TMC0542 | Applied Statistics | yes |
| -3- | TMC0543 | Real Estate Investment | yes |
| -4- | TMC0544 | Surveying | yes |
| -5- | TMC0545 | Marine Navigation | yes |
| -6- | TMC0546 | Aviation | yes |
| -7- | TMC0547 | Leisure Library | yes |
| -8- | TMC0548 | Securities Analysis | yes |
| -9- | TMC0549 | Business Decisions | yes |
| -10- | TMC0550 | Math Utilities | yes |
| -11- | TMC0551 | Electrical Engineering | yes |
| -12- | TMC0554 | Agriculture (ISU ©1981) | yes |
| -13- | TMC0553 | Structural Engineering (rev A, ©1981) | yes |
| -13- | TMC0555 | RPN Simulator | yes |
| -12- | ? | Surveying / Italy | no |
| -16- | ZA5526 | Loran-C Navigation | no |

Customer and government modules (ROM code; "dumped" = image on Datamath):

| ROM code | Customer / application | Dumped |
|---|---|---|
| ZA5501 | Reynolds, COMPEG 2001 | |
| ZA5502 | USMC Harrier flight computer | |
| ZA5505 | Lloyd, insurance fee | |
| ZA5506 | SOVAC, loan calculator | |
| ZA5507 | Schenck, balancing module CAB (1978) | yes |
| ZA5511 | IMCO DrilMod, mud drill | yes |
| ZA5514 | White Trucks, truck application | |
| ZA5528 | EDF EEC-5, energy | |
| ZA5535 | Allianz Leben 1, insurance fee | yes |
| ZA5537 | Schenk NAVIPROG 2000 | yes |
| ZA5538 | BMF Vermessung (Bayern) | yes |
| ZA5539 | Olin, Pool Water Analysis (TI-58C with keyboard mask) | |
| ZA5542 | Nordstern, insurance fee | |
| ZA5548 | REC-20, real estate | |
| ZA5555 | Agrippina, insurance fee | |
| ZA5557 | Kodak Q-700 Program Adapter | |
| ZA5560 / CD5560 | M29 81 mm mortar, "Special Situation" | yes |
| ZA5568 / CD5568 | M109 155 mm | yes |
| ZA5573 | LVM, insurance | |
| ZA5574 | Surveying ("SURV CROM II") | yes |
| ZA5595 | Sanilabel, energy | |
| CD5606 | MOD TEN, college funding | |
| CD5611 | Bossard, screw connections | |
| ZA5613 / CD5613 | Halliburton, Cementing Module -1- (1980) | yes |
| CD5628 | COMP-U-SPEC, truck specification | |
| CD5642 | M29 81 mm mortar | |
| CD5649 | WG&L tax planner 1981/82 | |
| CD5661 | USMC AV-8C flight computer | |
| ZA5665 / CD5665 | COPRHEAD 155 mm | yes |
| CD5691 | IMCO MudMod | |
| CD5704 | WG&L tax planner 1983/84 | |
| CD5713 | Allianz 2, insurance fee | yes |
| — | Scot Ware CL 4, Victoria (insurance) | |

Datamath's note: the copyright of the recorded images remains with Texas Instruments or the third parties; commercial
use is prohibited.

## Where Datamath and the hardware disagree

- **TI-58C clock.** Datamath: TI-58/58C/59 bond D0 to pin 14 and leave the DSCOM oscillator off. Measured on a TI-58C:
  no clock chip on the board, pin 14 carries the oscillator node, no D0 ([Clocks.md](Clocks.md)). Reported to the museum's curator, who agreed to correct the pages (2026-11-28).
- **TP0335 package.** Datamath shows the TP0240 as an 8-pin DIP; on the own TI-59 the PHI pins of its TP0335 were pins
  4 and 10, so that part has a larger package (unverified which).
- **TI-58 vs TI-59 detection.** Datamath: "the TI-58 is identified by a diode between D7–KR, the TI-59 detects the card
  sense switch between D10–KR" — this matches the ROM and the TI-58 measurements
  ([../Keyboard/Keyboard-Matrix.md](../Keyboard/Keyboard-Matrix.md)).
