# The Printer Interrupt

Summary: Why an invalid nibble at a register boundary stops the PC-100 mid-line, and the rules for using it in a program.
Scope: TI-59, TI-58, TI-58C
Sources: TI-59-ROM/disasm/printerinterrupt.md, PPC-NOTES
Status: draft

*Carried over from the first analysis of the ROM (2026, kept in the private TI-59-Material) and not re-checked against the current listings. Where it disagrees with `TI-59-ROM/disasm/printerinterrupt.md`, the other document wins; known conflicts are in [../Open-Questions.md](../Open-Questions.md).*

How the code is made and how it works in the ROM: `TI-59-ROM/disasm/printerinterrupt.md`. Dot timing revealed by it: [PC-100-Timing.md](PC-100-Timing.md).

## Printer abort via an invalid nibble at a register boundary

### Behavior

Inserting a program step with nibble pair `F1` (units nibble = `0xF`, tens nibble = `0x1`) at a program address that is a **multiple of 8** causes the PC-100C printer to abort mid-line. The associated keycode (computed as `1×10 + 15 = 25`) still executes correctly. The printer interruption happens as a side effect, after the keycode finishes executing.

By using different keycodes as the "base" (i.e. different tens nibbles), the timing of the abort relative to the print head's position can be varied, allowing different amounts of the line to be printed before truncation.

### Why Only at Multiples of 8

Program steps are stored 8 per RAM register (2 nibbles per step × 8 steps = 16 nibbles per register). A step at address `N` occupies:

- **units nibble** at nibble position `(N & 7) * 2`
- **tens nibble** at nibble position `(N & 7) * 2 + 1`

Only when `N & 7 == 0` (i.e. `N` is a multiple of 8) does the units nibble land at **nibble position 0** of the register.

In the TMS0500 chip family, nibble position 0 is the only nibble physically connected to the external I/O bus during the RAM-read phase of the clock cycle. Nibbles at positions 2, 4, 6, … are internal to the digit-serial ALU and never appear on the external bus during a fetch. This makes nibble position 0 the only one visible to peripherals such as the printer.

### Why `0xF` Disrupts the Printer

`0xF` = `1111` in binary — all four bits asserted simultaneously. Normal print character codes use values 0–9 (maximum `1001` in binary). Seeing all four bits high on the data bus during a RAM fetch — rather than from a deliberate `OUT PRT` instruction — does not correspond to any valid character. The PC-100C printer's control logic interprets this all-bits-set pattern as an abort/reset signal, distinguishable from valid character data precisely because no normal character ever produces it.

### Why the Abort Happens After Command Execution

The interrupt is not triggered during the fetch itself. The ROM's key dispatch loop outputs the raw fetched nibble data back to the I/O port as part of its "key accepted" status signal (the TI-59 uses I/O feedback for the key matrix). This output happens *after* the keycode handler returns — i.e. at the end of command execution — which is when the `0xF` value is presented on the I/O bus and the printer sees it.

### Timing Control via Base Keycode

The base keycode executes normally for its full duration. Different keycodes take different numbers of clock cycles (a simple digit entry is fast; a trig function is slow). Since the printer runs asynchronously at a fixed mechanical rate, firing the abort signal later in the printer's scan (by using a slower keycode) results in more of the line being printed before truncation. The base keycode effectively acts as a programmable delay before the abort.

### Summary

| Factor | Mechanism |
|---|---|
| Only at multiples of 8 | Nibble 0 of a register is the only nibble on the external I/O bus during RAM fetch |
| `0xF` triggers abort | All-bits-set pattern matches printer's hardware abort/reset control signal |
| Correct keycode executes | `1×10 + 15 = 25` is a valid keycode; ROM does plain arithmetic, no validation |
| Abort timing is tunable | Different base keycodes have different execution times, delaying the abort signal |

---

## Using the Printer Interrupt in Practice

The following constraints apply when exploiting this quirk in a program (from documented usage):

### 1. Execution is transferred to location 000

After the printer interrupt fires, the ROM calls **location 000 as a subroutine** (pushing a return address onto the call stack) and then jumps there. This reveals that the mechanism is ROM-mediated, not a raw hardware bus event: the ROM explicitly detects the invalid-nibble condition and branches to a fixed handler address.

To prevent the program from halting or misbehaving at 000, the instruction `[INV][SBR]` (return from subroutine) must be placed there. This turns location 000 into a one-step no-op interrupt handler: the return pops the address that was pushed by the call, and execution resumes at the step immediately following the printer-interrupt step.

### 2. The display must contain zero

The ROM's post-execution routine checks BCD validity of the fetched nibbles. Units nibble `0xF` (= 15) exceeds the valid BCD range of 0–9, setting a carry/overflow flag. The ROM branches to the printer-interrupt code path **only when the display register is zero**. If the display is non-zero, the branch condition fails and execution continues without triggering the interrupt. The display must therefore be zeroed (e.g. by storing 0 or clearing) before the trigger step is reached.

### 3. No error conditions or EE display mode

For the same reason as above — the ROM checks the display register state as a guard condition — the program must not be in an error state or scientific notation (EE) display mode when the trigger executes. Both conditions alter flags that cause the ROM's handler to fall through to normal execution instead of taking the printer-interrupt path.

### 4. All labels must precede the printer-interrupt step

The trigger must be at a program address that is a **multiple of 8**. Label instructions (`LBL`) consume program step addresses. Labels placed after the trigger step do not affect its address, but they may themselves land on a multiple-of-8 boundary and accidentally trigger the mechanism on a subsequent run, or they may shift other steps whose addresses matter. Placing all labels at lower addresses than the printer-interrupt step keeps the address layout predictable.

### Usage summary

| Requirement | Reason |
|---|---|
| `[INV][SBR]` at location 000 | ROM calls 000 as a subroutine; this makes it return and continue normally |
| Display = 0 at trigger | ROM guard condition for the printer-interrupt branch |
| No error / no EE mode at trigger | ROM guard conditions for the same branch |
| All labels before the trigger step | Prevents accidental triggering and keeps address arithmetic stable |

---
