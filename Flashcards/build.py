import json, glob, os, html, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")

SRC_LABEL = {
    "25-1": "25-1 · 我的家乡冬天比北京暖和（课文一）",
    "25-2": "25-2 · 我的家乡冬天比北京暖和（课文二）",
    "26-1": "26-1 · 我们国家的菜没有四川菜那么辣（课文一）",
    "26-2": "26-2 · 我们国家的菜没有四川菜那么辣（课文二）",
    "27-1": "27-1 · 上海跟北京不一样（课文一）",
    "27-2": "27-2 · 上海跟北京不一样（课文二）",
    "28-1": "28-1 · 秋天要到了（课文一）",
    "28-2": "28-2 · 秋天要到了（课文二）",
    "29-1": "29-1 · 今天下午你去哪儿了？",
    "29-2": "29-2 · 他还没回来呢",
    "31-1": "31-1 · 我试了试这件毛衣",
    "31-2": "31-2 · 她买了不少工艺品",
    "32-1": "32-1 · 我下了课就去看房子",
    "32-2": "32-2 · 我搬家了",
    "34-1": "34-1 · 我不想再吃食堂的菜了",
    "34-2": "34-2 · 还是你点菜吧",
}

LESSON_ORDER = ["25", "26", "27", "28", "29", "31", "32", "34"]
LESSON_TITLE = {
    "25": "Lesson 25 · Weather & comparison",
    "26": "Lesson 26 · Food & taste",
    "27": "Lesson 27 · Travel, cities & climate",
    "28": "Lesson 28 · Autumn, plans & cameras",
    "29": "Lesson 29 · Phone calls & 了",
    "31": "Lesson 31 · Shopping & returns",
    "32": "Lesson 32 · Renting & moving",
    "34": "Lesson 34 · Restaurants & ordering",
}

cards = []
for rm in LESSON_ORDER:
    path = os.path.join(DATA, rm + ".json")
    with open(path, encoding="utf-8") as f:
        rows = json.load(f)
    for r in rows:
        r.setdefault("type", "word")
        r.setdefault("hi", False)
        r.setdefault("notes", "")
        assert r["type"] in ("word", "pattern"), r["id"]
        assert len(r["ex"]) >= 2, "need 2 examples: " + r["id"]
        cards.append(r)

# ---- sanity: unique ids ----
ids = [c["id"] for c in cards]
dupes = {i for i in ids if ids.count(i) > 1}
if dupes:
    sys.exit("duplicate ids: " + ", ".join(sorted(dupes)))

words = [c for c in cards if c["type"] == "word"]
pats = [c for c in cards if c["type"] == "pattern"]
hi = [c for c in cards if c["hi"]]

# =====================================================================
# 1. MARKDOWN DECK
# =====================================================================
md = []
md.append("# Chinese Flashcards · Lessons 25–34\n")
md.append("Built only from the vocabulary and sentences in your course slides "
          "(`Mark Down Files/25-1 … 34-2`). **%d cards** — %d vocabulary + %d sentence-pattern cards.\n"
          % (len(cards), len(words), len(pats)))
md.append("> **How to use:** cover the lower half of each card, read the Chinese aloud, "
          "then check pinyin + English. Cards marked **★ HIGH PRIORITY** repeat across lessons.\n")
md.append("---\n")

for rm in LESSON_ORDER:
    group = [c for c in cards if c["src"].startswith(rm + "-")]
    md.append("## %s" % LESSON_TITLE[rm])
    md.append("*%d cards*\n" % len(group))
    for c in group:
        star = " ★ HIGH PRIORITY" if c["hi"] else ""
        kind = "Sentence pattern" if c["type"] == "pattern" else "Vocabulary"
        md.append("---")
        md.append("**Card %s**%s" % (c["id"], star))
        md.append("")
        md.append("- **Chinese:** %s" % c["cn"])
        md.append("- **Pinyin:** %s" % c["py"])
        md.append("- **English Meaning:** %s" % c["en"])
        md.append("- **Sentence Structure / Example:**")
        for i, (zh, py, en) in enumerate(c["ex"], 1):
            md.append("  %d. %s" % (i, zh))
            md.append("     *%s*" % py)
            md.append("     → %s" % en)
        md.append("- **Notes:** %s" % (c["notes"] or kind))
        md.append("- **Source:** %s" % SRC_LABEL[c["src"]])
        md.append("")
    md.append("")
    md.append("")

md.append("---\n")
md.append("## Summary\n")
md.append("| Lesson | Cards | High priority |")
md.append("|---|---|---|")
for rm in LESSON_ORDER:
    group = [c for c in cards if c["src"].startswith(rm + "-")]
    md.append("| %s | %d | %d |" % (LESSON_TITLE[rm], len(group), len([g for g in group if g["hi"]])))
md.append("| **Total** | **%d** | **%d** |" % (len(cards), len(hi)))

md.append("""
### Files used
All 18 files were read. Coverage:

| File | Status |
|---|---|
| 25-1, 25-2 | ✅ used |
| 26-1, 26-2 | ✅ used |
| 27-1, 27-2(1) | ✅ used |
| 28-1(1), 28-2 | ✅ used |
| 29-1, 29-2 | ✅ used |
| 30-1 | ⏭️ skipped — byte-for-byte duplicate of 29-2 (他还没回来呢) |
| 30-2 | ⏭️ skipped — byte-for-byte duplicate of 29-1 (今天下午你去哪儿了？) |
| 31-1, 31-2 | ✅ used |
| 32-1, 32-2 | ✅ used |
| 34-1, 34-2 | ✅ used |

No file was skipped for lack of Chinese content — every lesson file carried a
生词 (new words) list, so all of it went in.

### Notes on sourcing
- Every card's Chinese headword and at least one example sentence come straight from the slides.
- A small number of second examples are short variations built **only** from that lesson's own
  vocabulary, where the slides gave just one example sentence.
- Pinyin uses tone marks; neutral tones follow the textbook (暖和 nuǎnhuo, 凉快 liángkuai,
  商量 shāngliang, 麻烦 máfan).
""")

md_path = os.path.join(ROOT, "Chinese_Flashcards_All.md")
with open(md_path, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(md))

print("cards:", len(cards), "| words:", len(words), "| patterns:", len(pats), "| high:", len(hi))
for rm in LESSON_ORDER:
    print("  lesson", rm, len([c for c in cards if c["src"].startswith(rm + "-")]))
print("wrote", md_path)

# =====================================================================
# 1b. ANKI / EXCEL CSV (Front | Back)
# =====================================================================
import csv
csv_path = os.path.join(ROOT, "Chinese_Flashcards_Anki.csv")
with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL)
    w.writerow(["Front", "Back", "Lesson", "Source", "Priority"])
    for c in cards:
        back = ["<b>%s</b>" % c["py"], c["en"], ""]
        for zh, py, en in c["ex"]:
            back.append("<b>%s</b><br><i>%s</i><br>%s" % (zh, py, en))
            back.append("")
        if c["notes"]:
            back.append("Note: " + c["notes"])
        w.writerow([c["cn"], "<br>".join(back), c["src"].split("-")[0],
                    SRC_LABEL[c["src"]], "high" if c["hi"] else ""])
print("wrote", csv_path)

# =====================================================================
# 2. INTERACTIVE HTML DECK  (data injected as JSON)
# =====================================================================
payload = json.dumps(cards, ensure_ascii=False, separators=(",", ":"))
lessons = json.dumps([{"k": rm, "t": LESSON_TITLE[rm]} for rm in LESSON_ORDER], ensure_ascii=False)

TEMPLATE_PATH = os.path.join(ROOT, "template.html")
with open(TEMPLATE_PATH, encoding="utf-8") as f:
    tpl = f.read()
out = tpl.replace("/*__DATA__*/", payload).replace("/*__LESSONS__*/", lessons)
html_path = os.path.join(ROOT, "Chinese_Flashcards.html")
with open(html_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(out)
print("wrote", html_path, len(out), "bytes")

# repo-root index.html -> GitHub Pages serves it at the bare repo URL,
# which is the short link you want on a phone
index_path = os.path.join(os.path.dirname(ROOT), "index.html")
with open(index_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(out)
print("wrote", index_path, len(out), "bytes")
