# Conventions

These rules apply to every document in this repository. They exist so that an agent can trust a fact, find out where it
came from, and tell a verified fact from a guess. They follow the sibling reference repositories of the Sharp families
(`PC-1600-Ref`), adapted to the TI-58/58C/59.

## Layout

One folder per topic (`CPU/`, `Memory/`, `Keyboard/`, …), each with a `README.md` that says what questions it answers.
The model is visible in the file name: `TI-59-…`, `TI-58-…`, `TI-58C-…`, no prefix for all three (the TI-58 and TI-59
share one ROM; the TI-58C has its own). `INDEX.md` lists every document; it is generated.

`sources/` holds the source catalogue. `tools/` holds the scripts; `skills/` the router skill.

## File header

Every document starts with a title and four lines:

```
# TI-58C Clock

Summary: One sentence: what question this document answers.
Scope: TI-58C (not TI-59/58: see Clocks.md)
Sources: SM-5859 p.4, DM-TMC0580, HW:2026-10-23 unit B
Status: draft | cited | ROM-verified | emulator-verified | measured
```

`Status` is the weakest state of any section. `draft`: partly unsourced, or carried over from an older analysis and not
re-checked. `cited`: every fact traces to a source document. `ROM-verified`: checked in the annotated ROM listings.
`emulator-verified`: also observed in Calc-U-59 running the unmodified ROM. `measured`: observed on a real calculator
(unit and date in the text).

## Citations

| Form | Meaning |
|---|---|
| `[S:<ID> p.<n>]` | Document `<ID>` from [`sources/sources.yaml`](sources/sources.yaml), PDF page `<n>`. |
| `[ROM:TI-59-ROM/disasm/<file>@<addr>]` | Checked in the annotated ROM listing, e.g. `[ROM:TI-59-ROM/disasm/TI59-commented.asm@0657]`. |
| `[EMU:<scenario>]` | Observed in Calc-U-59 running `<scenario>`. |
| `[HW:<date> <unit>]` | Measured on a real unit (units: `Measurements/Methods-and-Units.md`). |

Text carried over from older documents cites in prose. It stays as it is; new and revised text uses the forms above.
Never cite a path on the maintainer's machine; the `local` field of `sources.yaml` is the only place for one.

## Source rank

1. Measurements on real hardware; ROM code and emulator observation of it.
2. Texas Instruments documents: service manual, owner's manuals; patents.
3. Period books.
4. Newsletters (TI PPC Notes, 52-Notes, DISPLAY), Datamath, Sladký's guide, web pages.
5. Emulator source code of other emulators: a hint where to look, never an authority.

When sources disagree the higher rank wins, and the disagreement is recorded, never resolved silently: give both values
with their sources and add an entry to [`Open-Questions.md`](Open-Questions.md) with a proposed test. Mark guesses as
`(unverified)`.

## Style

- English, terse, tables first. ROM addresses as four hex digits (`0657`, also `0x0657` in older text).
- Distil facts in your own words; short quotes of names are fine.
- One topic per file. Cross-link instead of repeating.
- Size: 5-25 KB per file is the target, 50 KB the limit. Split by question, at `##` headings.
- Terms follow the Calc-U glossary: *Model* (TI-58, TI-58C, TI-59), *Product* (Calc-U-59), *module* (Solid State
  Software module, TMC0540 CROM).
- A new fact goes into the topic folder that owns the hardware; if it concerns two, the other topic's README links to it.
- Firmware behaviour that is a reading of the ROM belongs in the annotated listings (TI-59-ROM); documents here cite
  them and keep only what the hardware does.

## Tools

```sh
python3 tools/index.py          # regenerate INDEX.md and the file tables in the topic READMEs (--check: only compare)
python3 tools/check.py          # headers, links, sizes, citations, private paths, generated files up to date
```

Run `check.py` before every commit. Both need only Python 3, no packages.
