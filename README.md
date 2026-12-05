# Chinese · Semester 3 — flashcards & lecture notes

Chinese course study material: lecture slides converted to Markdown, plus a generated
flashcard deck (**216 cards**, 2 example sentences each).

## What's here

| Path | Contents |
|---|---|
| `Flashcards/Chinese_Flashcards.html` | Interactive deck — flip to reveal, `←` `→` navigate, `space` reveal, `s` shuffle, filter by lesson, ★ high-priority filter |
| `Flashcards/Chinese_Flashcards_All.md` | Printable deck, same cards in plain Markdown |
| `Flashcards/Chinese_Flashcards_Anki.csv` | Anki / Excel import (Front, Back, Lesson, Source, Priority) |
| `Flashcards/data/*.json` | Card source data, one file per lesson |
| `Flashcards/build.py` | Regenerates the `.md`, `.csv` and `.html` from `data/` + `template.html` |
| `Mark Down Files/*.md` | Lecture slides converted to text (the source material) |

## Lessons covered

Lessons 25–28 (weather, food, travel, autumn), 29 (phone calls, `了`), 31 (shopping),
32 (renting a flat), 34 (restaurants).

`30-1.md` / `30-2.md` are duplicates of `29-2.md` / `29-1.md`, so they are not re-carded.

## Rebuild the deck

```bash
python Flashcards/build.py
```

Requires only the Python standard library. Edit `Flashcards/data/*.json` to add or fix
cards, then re-run — all three output files are regenerated.

## Card format

Each card: Chinese headword · pinyin with tone marks · English meaning ·
**2 example sentences** (Chinese + pinyin + English) · notes · source slide.
