# TI-58 / TI-58C / TI-59 Reference

Hardware reference for the Texas Instruments TI-58 (1977), TI-59 (1977) and TI-58C (1979) programmable calculators and
their PC-100 printer: the TMC0501 processor, memory, display, keyboard, card reader, Solid State Software modules, and
measurements made on real units.

It is the knowledge base behind the **Calc-U-59** emulator (a product of the [Calc-U](https://github.com/tinue/Calc-U)
family) and for anyone writing about, programming or repairing these machines. Every document says where its facts come
from and how far they are verified; many are measured on real calculators.

## Find what you need

The documents are grouped by **topic**. The model is in the file name: `TI-59-…`, `TI-58-…`, `TI-58C-…`, no prefix means
all three. [`INDEX.md`](INDEX.md) lists every document in one table.

| Topic | Folder | In it |
|---|---|---|
| The models | [`Machines/`](Machines/README.md) | chips, ROM image, clocks, service-manual facts |
| Processor | [`CPU/`](CPU/README.md) | TMC0501 registers, instruction set, ALU, CPU–SCOM bus |
| Memory | [`Memory/`](Memory/README.md) | ROM, RAM and the partition, TI-58C extra cells, constant ROM |
| Display | [`Display/`](Display/README.md) | multiplexing, glyphs, C indicator, afterglow |
| Keyboard | [`Keyboard/`](Keyboard/README.md) | scan, debounce, card and printer lines in the matrix |
| Card reader | [`Card-Reader/`](Card-Reader/README.md) | passes, bank format, timing, recovering cards |
| Printer | [`Printer/`](Printer/README.md) | PC-100 interface, busy and dot timing, the printer interrupt |
| Modules | [`Modules/`](Modules/README.md) | TMC0540 CROM, image layout, PRG SOURCE |
| Firmware | [`Firmware/`](Firmware/README.md) | ROM behaviour where it matters for the hardware |
| Programming | [`Programming/`](Programming/README.md) | HIR and other keycode techniques |
| Measurements | [`Measurements/`](Measurements/README.md) | units, methods, timing results |

What is missing or contradictory: [`Open-Questions.md`](Open-Questions.md). How facts are sourced and rated:
[`CONVENTIONS.md`](CONVENTIONS.md), [`sources/sources.yaml`](sources/sources.yaml).

## The ROM

The ROM dumps of all three models and of the 14 TI modules, and the annotated disassemblies with their guides
(`TI59-ROM-Guide.md`, `TI58C-ROM-Guide.md`, fast mode, printer interrupt), are in
[TI-59-ROM](https://github.com/tinue/TI-59-ROM). Documents here cite them as `TI-59-ROM/disasm/<file>`; firmware
behaviour is described there, not here.

## Using it with Claude Code

Install the router skill, so that an agent working on a TI-59 project elsewhere reads only the page it needs:

```sh
git clone https://github.com/tinue/TI-59-Ref.git
mkdir -p ~/.claude/skills
ln -s "$PWD/TI-59-Ref/skills/ti-58-59" ~/.claude/skills/ti-58-59
```

The skill also uses TI-59-ROM and Calc-U when they are cloned next to this repository. Inside this repository an agent
opens `INDEX.md` or the topic `README.md` first.

## Related repositories

| Repository | What |
|---|---|
| [TI-59-ROM](https://github.com/tinue/TI-59-ROM) | ROM dumps, module files, annotated disassemblies, ROM traces |
| [Calc-U](https://github.com/tinue/Calc-U) | Emulators; `products/calc-u-59/` emulates the TI-58, TI-58C and TI-59 |
| [TI-59-Printer-Art](https://github.com/tinue/TI-59-Printer-Art) | Dot pictures on the PC-100 with the printer interrupt |

Collected material behind this repository (manuals, newsletters, third-party emulators) is private and not published.

## Working on this repository

```sh
python3 tools/index.py     # regenerate INDEX.md and the file tables of the topic READMEs
python3 tools/check.py     # headers, links, sizes, citations, private paths, generated files
```

## License

Copyright (C) 2026 Martin Erzberger.

- **Documents** (all Markdown files, including the skill) are licensed under
  [Creative Commons Attribution-ShareAlike 4.0 International](LICENSE-CC-BY-SA) (CC BY-SA 4.0).
- **Programs** (`tools/`) are free software under the [GNU General Public License, version 3](LICENSE-GPL).

Texas Instruments, TI-58, TI-58C, TI-59 and PC-100 are trademarks of Texas Instruments. TI's manuals, ROMs and the
third-party documents cited here remain the property of their owners and are not covered by these licenses.
