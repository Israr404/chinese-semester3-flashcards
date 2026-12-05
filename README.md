# Chinese · Semester 3 — flashcards & lecture notes

Chinese course study material: lecture slides converted to Markdown, plus a generated
flashcard deck (**216 cards**, 2 example sentences each).

## What's here

| Path | Contents |
|---|---|
| `index.html` | **The app** — one self-contained file: branded landing page + the flashcard study view |
| `Flashcards/Chinese_Flashcards.html` | Identical copy kept inside the folder |
| `Flashcards/Chinese_Flashcards_All.md` | Printable deck, same cards in plain Markdown |
| `Flashcards/Chinese_Flashcards_Anki.csv` | Anki / Excel import (Front, Back, Lesson, Source, Priority) |
| `Flashcards/data/*.json` | Card source data, one file per lesson |
| `Flashcards/build.py` | Regenerates the `.md`, `.csv` and both `.html` files from `data/` + `template.html` |
| `Mark Down Files/*.md` | Lecture slides converted to text (the source material) |
| `Resource/` | Study resource as Markdown + two HTML builds: `chinese-lessons-resource.html` (v1 — lesson-first navigation, uniform mobile UI, no digits) and `chinese-semester3-resource.html` (v0 — four tabs) |

## The two screens

**Home** — 北航 · 我们一起学汉语. Live card preview, deck stats, and one tile per lesson
showing its card count and how many high-priority words it holds. Tapping a tile starts
that lesson; a "continue" link appears once you've studied something
(progress is saved in the browser, so it survives closing the tab).

**Study** — the card. Chinese first, tap/space to reveal pinyin, meaning and **two
example sentences** with pinyin and translation. Filter by lesson, filter to
★ high-priority words only, shuffle, or reset to slide order. `←`/`→` move,
`space` reveals, `s` shuffles, `esc` returns home.

No frameworks, no network requests, no tracking — a single HTML file that works offline.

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


## Hanbu app — free deployment

`hanbu/` is an installable web app (PWA): manifest, service worker, icons and the
whole app in one `index.html`. `Resource/hanbu-app.html` is the same app as a single
shareable file.

**Live URL** (GitHub Pages, free):

```
https://<user>.github.io/chinese-semester3-flashcards/hanbu/
```

Open it on a phone → browser menu → *Add to Home Screen* → it runs fullscreen and
keeps working offline (the service worker caches the shell).

Rebuild both copies with:

```powershell
python Resource/build_app.py
```

Free hosting options for a static file like this: GitHub Pages, Cloudflare Pages,
Netlify, Vercel and Surge — all have a $0 tier that is enough here. Store
publication is the only paid step (Google Play one-off fee, Apple yearly).
