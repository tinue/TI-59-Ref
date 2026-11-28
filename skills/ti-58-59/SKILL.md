---
name: ti-58-59
description: Points to the TI-58 / TI-58C / TI-59 hardware reference (TI-59-Ref) and, if cloned alongside, the ROM dumps and annotated disassemblies (TI-59-ROM) and the Calc-U-59 emulator. Use whenever a task needs facts about these calculators or the PC-100 printer — TMC0501 registers and instruction set, ROM and RAM layout, SCOM, constant ROM, display, keyboard scan, card reader, Solid State Software modules (TMC0540), clocks and timing measured on real units, printer timing, ROM routines and addresses — or when writing keycode programs that depend on such details.
---

# TI-58 / TI-58C / TI-59 — research router

<!-- Install: symlink (or copy) this folder to ~/.claude/skills/ti-58-59/. See the repository README. -->

## Where the files are

`$REF` is the local clone of **TI-59-Ref** ([github.com/tinue/TI-59-Ref](https://github.com/tinue/TI-59-Ref)).

1. If this skill folder is a symlink, `$REF` is two levels above its real path:
   `realpath ~/.claude/skills/ti-58-59/../..`
2. Otherwise use this line (edit it if you copied the folder): `REF=~/TI-59-Ref`

Other repositories are used only if present: look next to `$REF` first (`$REF/..`, the family folder of the
maintainer's layout `ti/TI-59/`), then one and two levels up. If one is missing when a task needs it, tell the user
which repository to clone instead of guessing.

| Name | Repository | What |
|---|---|---|
| `$ROM` | `TI-59-ROM` ([GitHub](https://github.com/tinue/TI-59-ROM)) | ROM dumps, module files, annotated listings and ROM guides (`disasm/`), traces |
| `$EMU` | `Calc-U`, folder `products/calc-u-59/` ([GitHub](https://github.com/tinue/Calc-U)) | Calc-U-59, the emulator, with the harness `calcu --product c59` |

## How to use the corpus

**This skill is a router, not a reading list.** Identify the topic, open the topic's `README.md`, then the one
document it names.

1. Topic → folder under `$REF/` (table below). Model → file name prefix: `TI-59-…`, `TI-58-…`, `TI-58C-…`; no prefix
   is all three. The TI-58 and TI-59 share one ROM; the TI-58C has its own.
2. Not sure? Read `$REF/INDEX.md` (one line per document: model, status, size, what it answers).
3. **Files over 25 KB: never read whole.** `grep -n '^## ' <file>`, then read the line range you need.
4. Trust the header: `Status` is `draft` < `cited` < `ROM-verified` < `emulator-verified`; `measured` means observed on
   a real unit. Say so when you rely on a `draft` document. Conflicts and unknowns are in `$REF/Open-Questions.md`.
5. What a ROM routine or address *does* comes from the annotated listings, never from a hex dump:
   `$ROM/disasm/TI59-commented.asm` (TI-59 and TI-58), `$ROM/disasm/TI58C-commented.asm`; the narrative guides
   `$ROM/disasm/TI59-ROM-Guide.md` and `TI58C-ROM-Guide.md`; label tables `*-labels.asm`. They are large: grep them.

## Topic → folder

| Topic | Folder (`$REF/…`) | Typical question |
|---|---|---|
| Models, chips, ROM image, clocks, service manual | `Machines/` | Which chips does a TI-58C have? What clock does a TI-59 run at? |
| TMC0501 registers, instruction set, ALU, bus | `CPU/` | What does `KR` hold after a scan? How is a branch encoded? |
| ROM/RAM layout, partition, TI-58C E000–E003, constant ROM | `Memory/` | Where are program steps in RAM? |
| LED display | `Display/` | Which B nibble makes a minus? |
| Keyboard scan, debounce, card/printer lines | `Keyboard/` | Why does the blink slow down on the printer? |
| Card reader | `Card-Reader/` | Bytes per pass, timing, bank format |
| PC-100 printer | `Printer/` | Busy time of a line, dot timing, printer interrupt |
| Solid State Software modules | `Modules/` | Module header layout, PRG SOURCE |
| Firmware behaviour tied to hardware | `Firmware/` | Error blink loop |
| Keycode techniques | `Programming/` | HIR |
| Measurements on real units | `Measurements/` | Error blink and loop timings, methods |

## Running things

`$EMU` (Calc-U-59) runs the unmodified ROMs; its harness `calcu --product c59` traces key sequences and measures
times (`$EMU/docs/developer/Harness.md`). Check a claim there before stating it as fact; real-hardware numbers are in
`Measurements/`.

## Changing the corpus

Follow `$REF/CONVENTIONS.md` (document header, citations, source rank, 25 KB target). After an edit run
`python3 tools/index.py && python3 tools/check.py` in `$REF`. Questions with their expected documents are in `evals.md`
next to this file; re-run them after larger changes.
