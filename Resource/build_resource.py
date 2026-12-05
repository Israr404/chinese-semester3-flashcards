"""Build the Semester-3 Chinese learning resource (Markdown + HTML) from card data.

Sources:
  ../Flashcards/data/*.json   -> vocabulary + grammar-pattern cards (already verbatim from the slides)
  data/pron.json              -> English phonetic guides
  data/grammar.json           -> grammar points (structure + explanation + examples)
  data/reading_a.json         -> passages, lessons 25-28
  data/reading_b.json         -> passages, lessons 29-34
"""
import json, os, glob, html

ROOT = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(ROOT)
DATA = os.path.join(ROOT, "data")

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
SRC_LABEL = {
    "25-1": "25-1 · 我的家乡冬天比北京暖和（一）", "25-2": "25-2 · 我的家乡冬天比北京暖和（二）",
    "26-1": "26-1 · 我们国家的菜没有四川菜那么辣（一）", "26-2": "26-2 · 我们国家的菜没有四川菜那么辣（二）",
    "27-1": "27-1 · 上海跟北京不一样（一）", "27-2": "27-2 · 上海跟北京不一样（二）",
    "28-1": "28-1 · 秋天要到了（一）", "28-2": "28-2 · 秋天要到了（二）",
    "29-1": "29-1 · 今天下午你去哪儿了？", "29-2": "29-2 · 他还没回来呢",
    "31-1": "31-1 · 我试了试这件毛衣", "31-2": "31-2 · 她买了不少工艺品",
    "32-1": "32-1 · 我下了课就去看房子", "32-2": "32-2 · 我搬家了",
    "34-1": "34-1 · 我不想再吃食堂的菜了", "34-2": "34-2 · 还是你点菜吧",
}

POS_RULES = [
    ("adj", "adj."), ("adv", "adv."), ("measure word", "m.w."), ("interj", "interj."),
    ("prep", "prep."), ("conj", "conj."), ("num", "num."), ("pron", "pron."),
    ("particle", "part."), ("set phrase", "phrase"), ("n.", "n."), ("v.", "v."),
]

POS_OVERRIDE = {
    "零下": "adj.", "零上": "adj.", "为什么": "adv.", "过一会儿": "phrase",
}

def pos_of(note, cn=""):
    if cn in POS_OVERRIDE:
        return POS_OVERRIDE[cn]
    low = (note or "").lower().strip()
    for key, label in POS_RULES:
        if low.startswith(key):
            return label
    return "—"

def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

# ---------------------------------------------------------------- data
cards = []
for rm in LESSON_ORDER:
    cards += load_json(os.path.join(PARENT, "Flashcards", "data", rm + ".json"))
for c in cards:
    c.setdefault("type", "word")
    c.setdefault("hi", False)
    c.setdefault("notes", "")

pron = load_json(os.path.join(DATA, "pron.json"))
grammar = load_json(os.path.join(DATA, "grammar.json"))
reading = load_json(os.path.join(DATA, "reading_a.json")) + load_json(os.path.join(DATA, "reading_b.json"))

words = [c for c in cards if c["type"] == "word"]
patterns = [c for c in cards if c["type"] == "pattern"]

missing = sorted({c["cn"] for c in cards if c["cn"] not in pron and c["type"] == "word"})
if missing:
    raise SystemExit("missing pronunciation for: " + ", ".join(missing))

def pr(cn):
    return pron.get(cn, "—")

# ---------------------------------------------------------------- markdown
md = []
A = md.append
A("# Chinese Semester 3 — Learning Resource\n")
A("Built **only** from the lesson 25–34 slide exports (`Mark Down Files/25-1 … 34-2`). "
  "No outside vocabulary or sentences.\n")
A("**%d grammar points · %d vocabulary items · %d reading passages · %d flashcards**\n"
  % (len(grammar), len(words), len(reading), len(cards)))
A("> Pronunciation guides are approximate English spellings (`luhng`). The pinyin carries the "
  "tone — read the tone marks for accuracy.\n")
A("---\n")

A("## SECTION 1 — GRAMMAR 语法\n")
for g in grammar:
    A("### %s · %s" % (g["id"], g["point"]))
    A("")
    A("- **Structure:** `%s`" % g["structure"])
    A("- **Explanation:** %s" % g["expl"])
    A("- **Examples:**")
    for zh, py, en in g["ex"]:
        A("  - %s" % zh)
        A("    *%s*" % py)
        A("    → %s" % en)
    A("- **Source:** %s" % SRC_LABEL[g["src"]])
    A("")

A("---\n")
A("## SECTION 2 — VOCABULARY 词汇\n")
A("All %d vocabulary items from the 生词 lists. Grouped by lesson file.\n" % len(words))
for rm in LESSON_ORDER:
    group = [c for c in words if c["src"].startswith(rm + "-")]
    A("### %s — %d words\n" % (LESSON_TITLE[rm], len(group)))
    for c in group:
        ex = c["ex"][0]
        A("**%s** · %s · *%s* · %s · %s%s"
          % (c["cn"], c["py"], pr(c["cn"]), pos_of(c["notes"], c["cn"]), c["en"],
             " · ★ high priority" if c["hi"] else ""))
        A("> %s — *%s* — %s\n" % (ex[0], ex[1], ex[2]))
    A("")

A("---\n")
A("## SECTION 3 — READING 阅读\n")
for r in reading:
    A("### %s · %s" % (r["id"], r["title"]))
    A("*%s · %s* · **Key vocabulary:** %s\n"
      % (SRC_LABEL[r["src"]], ("Dialogue" if r["type"] == "dialogue" else "Passage"),
         "、".join(r["vocab"])))
    for who, zh, py, en in r["lines"]:
        A("- %s%s" % (("**%s：** " % who) if who else "", zh))
        A("  *%s*" % py)
        A("  → %s" % en)
    A("")
    A("**Questions:**")
    for i, (qz, qe) in enumerate(r["q"], 1):
        A("%d. %s" % (i, qz))
        A("   *%s*" % qe)
    A("")

A("---\n")
A("## SECTION 4 — FLASHCARDS 闪卡\n")
A("A balanced mix: %d vocabulary cards, %d grammar-pattern cards, %d of them marked "
  "★ high priority (words repeating across the slides).\n"
  % (len(words), len(patterns), len([c for c in cards if c["hi"]])))
for c in cards:
    tag = " · *grammar pattern*" if c["type"] == "pattern" else ""
    A("**%s** · %s · *%s* · %s%s%s"
      % (c["cn"], c["py"], pr(c["cn"]), c["en"],
         " · ★" if c["hi"] else "", tag))
    for zh, py, en in c["ex"][:2]:
        A("> %s — *%s* — %s" % (zh, py, en))
    A("")

A("---\n")
A("## Summary\n")
A("| Section | Items |")
A("|---|---|")
A("| 1. Grammar 语法 | %d points |" % len(grammar))
A("| 2. Vocabulary 词汇 | %d words |" % len(words))
A("| 3. Reading 阅读 | %d passages |" % len(reading))
A("| 4. Flashcards 闪卡 | %d cards (%d vocabulary + %d grammar patterns) |"
  % (len(cards), len(words), len(patterns)))
A("")
A("**Files used:** 25-1, 25-2, 26-1, 26-2, 27-1, 27-2(1), 28-1(1), 28-2, 29-1, 29-2, "
  "31-1, 31-2, 32-1, 32-2.pptx, 34-1, 34-2.\n")
A("**Files skipped:** `30-1.md` and `30-2.md` — byte-for-byte duplicates of `29-2.md` and "
  "`29-1.md` (same 生词, same dialogues), so their content is already covered by R9–R11.\n")

md_path = os.path.join(ROOT, "Chinese_Semester3_Learning_Resource.md")
with open(md_path, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(md))
print("wrote", md_path, len("\n".join(md)), "chars")

# ---------------------------------------------------------------- html
E = html.escape

def g_html():
    out = []
    for g in grammar:
        exs = "".join(
            '<div class="ex"><p class="zh cn">%s</p><p class="py">%s</p><p class="en">%s</p></div>'
            % (E(zh), E(py), E(en)) for zh, py, en in g["ex"])
        out.append(
            '<article class="gcard"><span class="gid">%s</span>'
            '<h3>%s</h3><p class="struct">%s</p><p class="expl">%s</p>%s'
            '<p class="src" style="font-size:11.5px;color:#8a90a6;margin:8px 0 0">%s</p></article>'
            % (E(g["id"]), E(g["point"]), E(g["structure"]), E(g["expl"]), exs,
               E(SRC_LABEL[g["src"]])))
    return "\n".join(out)

def vcard(c):
    ex = c["ex"][0]
    small = ' small' if len(c["cn"]) > 6 else ''
    tag = '<span class="tag g">pattern</span>' if c["type"] == "pattern" else \
          ('<span class="tag">★ key</span>' if c["hi"] else '<span class="tag">word</span>')
    return ('<article class="vcard"><div class="top"><div class="word cn%s">%s</div>%s</div>'
            '<p class="py">%s</p><p class="pron">%s</p>'
            '<p class="meta"><b>%s</b> %s</p>'
            '<div class="exline"><p class="zh cn">%s</p><p class="py">%s</p><p class="en">%s</p></div>'
            '</article>'
            % (small, E(c["cn"]), tag, E(c["py"]), E(pr(c["cn"])), E(pos_of(c["notes"], c["cn"])),
               E(c["en"]), E(ex[0]), E(ex[1]), E(ex[2])))

def r_html():
    out = []
    for r in reading:
        lines = "".join(
            '<div class="line"><div class="who">%s</div><div>'
            '<p class="zh cn">%s</p><p class="py">%s</p><p class="en">%s</p></div></div>'
            % (E(who) if who else "&nbsp;", E(zh), E(py), E(en)) for who, zh, py, en in r["lines"])
        chips = "".join('<span class="cn">%s</span>' % E(v) for v in r["vocab"])
        qs = "".join('<li class="cn">%s<em>%s</em></li>' % (E(qz), E(qe)) for qz, qe in r["q"])
        out.append(
            '<article class="passage"><h3 class="cn">%s · %s</h3>'
            '<p class="src">%s · %s</p>%s'
            '<div class="chips">%s</div>'
            '<div class="qs"><h4>Comprehension</h4><ol>%s</ol></div></article>'
            % (E(r["id"]), E(r["title"]), E(SRC_LABEL[r["src"]]),
               "Dialogue" if r["type"] == "dialogue" else "Passage", lines, chips, qs))
    return "\n".join(out)

def card_html(c):
    ex = c["ex"][0]
    small = ' small' if len(c["cn"]) > 6 else ''
    tag = '<span class="tag g">grammar</span>' if c["type"] == "pattern" else \
          ('<span class="tag">★ review</span>' if c["hi"] else '<span class="tag">vocab</span>')
    return ('<article class="vcard"><div class="top"><div class="word cn%s">%s</div>%s</div>'
            '<p class="py">%s</p><p class="pron">%s</p><p class="meta">%s</p>'
            '<div class="exline"><p class="zh cn">%s</p><p class="py">%s</p><p class="en">%s</p></div>'
            '</article>'
            % (small, E(c["cn"]), tag, E(c["py"]), E(pr(c["cn"])), E(c["en"]),
               E(ex[0]), E(ex[1]), E(ex[2])))

with open(os.path.join(ROOT, "template.html"), encoding="utf-8") as f:
    tpl = f.read()
out = (tpl
       .replace("__N_G__", str(len(grammar)))
       .replace("__N_V__", str(len(words)))
       .replace("__N_R__", str(len(reading)))
       .replace("__N_C__", str(len(cards)))
       .replace("__GRAMMAR__", g_html())
       .replace("__VOCAB__", "\n".join(vcard(c) for c in words))
       .replace("__READING__", r_html())
       .replace("__CARDS__", "\n".join(card_html(c) for c in cards)))

html_path = os.path.join(ROOT, "chinese-semester3-resource.html")
with open(html_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(out)
print("wrote", html_path, len(out), "chars")
print("counts: grammar=%d words=%d patterns=%d reading=%d cards=%d"
      % (len(grammar), len(words), len(patterns), len(reading), len(cards)))

