# Magnetic Card Reader (TMC0594)

Summary: How the TI-59 reads and writes a card bank (the ROM's commands, the card switch, 246 bytes per pass) and the bank format.
Scope: TI-59
Sources: SM-5859 pp.11-14, SLADKY-HW p.21, US4006455, DM-TMC0594, ROM:TI-59-ROM/disasm/TI59-commented.asm@16B2, HW:2026-10-20 (own TI-59)
Status: draft

The TI-59's card reader is driven by the TMC0594 magnetic I/O chip, which talks to the CPU over IDLE, EXT and IRG
[S:SM-5859 p.7]. The chip does the analog work and the decoding: the ROM only ever sees whole nibbles on EXT. Circuit:
[../Machines/Service-Manual-Facts.md](../Machines/Service-Manual-Facts.md); signal chain and the flux pattern on a card:
[Card-Recovery.md](Card-Recovery.md); timing: [Card-Read-Timing.md](Card-Read-Timing.md).

## A pass

A pass reads or writes **one bank of 246 bytes**. A card has two sides, one bank each; the card is turned over for the
second bank.

1. `Read` / `Write` makes the ROM poll the card switch with `TST.BUSY` at digit 10 (active = no card)
   ([../Keyboard/Keyboard-Matrix.md](../Keyboard/Keyboard-Matrix.md#peripheral-signals-in-the-matrix)).
2. An inserted card releases the switch; the ROM starts the motor with `CRD.RD` or `CRD.WR`.
3. `CRD.IN` reads one byte into EXT (`CRD.OUT` writes `KR[11:4]`). The TMC0594 holds the CPU (HOLD) while it needs
   time, so the ROM has no status check between bytes ([Card-Read-Timing.md](Card-Read-Timing.md)).
4. `CRD.OFF` ends the pass. A written bank is filed by its header byte 2 (3·(bank−1)).

The card switch also works while the calculator sits idle: a card pushed in without a key press starts the motor and is
read (confirmed on a real TI-59).

| Mnemonic | Effect |
|---|---|
| `CRD.RD` | Begin a read pass (motor on) |
| `CRD.WR` | Begin a write pass |
| `CRD.IN` | One byte from the card into EXT |
| `CRD.OUT` | One byte (`KR[11:4]`) to the card |
| `CRD.OFF` | End the pass |

The card routines are at `16B2`–`1796`. The checksum is a decimal digit sum with no redundancy: one bad nibble fails
the whole bank. Bank format and the firmware's checks: `TI-59-ROM/disasm/TI59-ROM-Guide.md` § "Magnetic cards".

## Bank format

*Carried over from the earlier analysis, from Sladký's guide [S:SLADKY-HW p.21]; check against the ROM guide.*

| Size | Contents |
|---|---|
| 1 nibble (`1n`) | Memory partition: page count (`12` = 159 steps, `13` = 239, `1C` = 959, …) |
| 1 nibble (`1n`/`0n`) | Data type: `11` = program, `10` = data or program + data |
| 1 nibble | Page number: `10`, `13`, `16`, `19` for banks 1–4 |
| 1 nibble | Protection: `00` = unprotected, `10` = protected |
| 30 registers × 8 bytes | Data, from the first register. Nibbles per byte `ba dc fe hg` for mantissa digits; `mp` exponent, `o` sign |
| 2 nibbles (`0n 0n`) | Checksum (the same value twice) |

Protection: a card written with `−n Write` sets SCOM[9] nibble 2, which blocks LRN, List, Op 08, trace and writes of
program banks (not a "module security code").
