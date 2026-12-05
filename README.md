# Chinese · Semester 3 — flashcards & lecture notes

Chinese course study material: lecture slides converted to Markdown, plus a generated
flashcard deck (**216 cards**, 2 example sentences each).

## What's here

| Path | Contents |
|---|---|
| `index.html` | The interactive deck, published at the repo root so GitHub Pages serves it at the bare URL |
| `Flashcards/Chinese_Flashcards.html` | Same interactive deck, named copy inside the folder |
| `Flashcards/Chinese_Flashcards_All.md` | Printable deck, same cards in plain Markdown |
| `Flashcards/Chinese_Flashcards_Anki.csv` | Anki / Excel import (Front, Back, Lesson, Source, Priority) |
| `Flashcards/data/*.json` | Card source data, one file per lesson |
| `Flashcards/build.py` | Regenerates the `.md`, `.csv` and `.html` from `data/` + `template.html` |
| `Mark Down Files/*.md` | Lecture slides converted to text (the source material) |

## 📱 Use it on your phone

**GitHub Pages (free, permanent link).** Enable it once:
Settings → Pages → *Deploy from a branch* → Branch `main`, folder `/ (root)` → Save.
After a minute the deck is live at:

```
https://<your-username>.github.io/chinese-semester3-flashcards/
```

Every `git push` to `main` updates that same link. Open it on your phone and use
*Add to Home Screen* — it then launches fullscreen like an app and works offline
once cached.

**No setup — render straight from the repo** (available immediately after pushing):

```
https://raw.githack.com/<user>/chinese-semester3-flashcards/main/index.html
https://cdn.jsdelivr.net/gh/<user>/chinese-semester3-flashcards@main/index.html
```

**Phone + laptop on the same Wi-Fi**, nothing uploaded (run in this folder):

```bash
python -m http.server 8000
# then open http://<your-laptop-ip>:8000/ on the phone
```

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
