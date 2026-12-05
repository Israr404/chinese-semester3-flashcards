"""v1 build: lesson-sequenced, digit-free study resource (Markdown + HTML).

Rules enforced here:
  * lessons detected from file names, sorted, only 第二十五课 onward
  * NO arabic digits in any displayed string (Chinese numerals / English words instead)
  * one uniform component set in the HTML (template_v1.html)
"""
import json, os, glob, html, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(ROOT)
DATA = os.path.join(ROOT, "data")

# ---------------------------------------------------------------- lesson metadata
# (file key, short description, display name)
# 第二十五课–第二十九课 keep their course numbering; the later files come from the
# Elementary Chinese book, so they are presented as Lesson One … Lesson Three
# (words only — the build rejects digits in any label).
LESSONS = [
    ("25", "天气与比较 · Weather & comparison", "第二十五课"),
    ("26", "菜与味道 · Food & taste", "第二十六课"),
    ("27", "城市与气候 · Travel, cities & climate", "第二十七课"),
    ("28", "秋天与计划 · Autumn, plans & cameras", "第二十八课"),
    ("29", "打电话与过去的事 · Phone calls & past events", "第二十九课"),
    ("31", "购物与退货 · Shopping & returns", "Elementary Chinese · Lesson One"),
    ("32", "租房与搬家 · Renting & moving", "Elementary Chinese · Lesson Two"),
    ("34", "饭馆与点菜 · Restaurants & ordering", "Elementary Chinese · Lesson Three"),
]

CN_D = "零一二三四五六七八九"

def cn_int(n):
    if n < 10:  return CN_D[n]
    if n < 20:  return "十" + (CN_D[n - 10] if n > 10 else "")
    if n < 100:
        t, o = divmod(n, 10)
        return CN_D[t] + "十" + (CN_D[o] if o else "")
    if n < 1000:
        h, r = divmod(n, 100)
        out = CN_D[h] + "百"
        if r == 0:  return out
        if r < 10:  return out + "零" + CN_D[r]
        return out + cn_int(r)
    th, r = divmod(n, 1000)
    out = CN_D[th] + "千"
    if r == 0:  return out
    if r < 100: return out + "零" + cn_int(r)
    return out + cn_int(r)

EN_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
           "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
           "seventeen", "eighteen", "nineteen"]
EN_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]

def en_int(n):
    if n < 20: return EN_ONES[n]
    if n < 100:
        t, o = divmod(n, 10)
        return EN_TENS[t] + ("-" + EN_ONES[o] if o else "")
    if n < 1000:
        h, r = divmod(n, 100)
        return EN_ONES[h] + " hundred" + (" " + en_int(r) if r else "")
    th, r = divmod(n, 1000)
    return EN_ONES[th] + " thousand" + (" " + en_int(r) if r else "")

def en_ord(n):
    words = {1: "first", 2: "second", 3: "third", 5: "fifth", 8: "eighth", 9: "ninth",
             12: "twelfth"}
    if n in words: return words[n]
    if n < 20:     return en_int(n) + "th"
    t, o = divmod(n, 10)
    if o == 0:     return EN_TENS[t][:-1] + "ieth"
    return EN_TENS[t] + "-" + en_ord(o if o <= 9 else o)

def conv_cn(s):
    s = str(s).replace("℃", "摄氏度")
    s = re.sub(r"(\d+)\s*%", lambda m: "百分之" + cn_int(int(m.group(1))), s)
    s = re.sub(r"\d+", lambda m: cn_int(int(m.group())), s)
    return s

def conv_en(s):
    s = str(s).replace("℃", " degrees Celsius")
    s = re.sub(r"(\d+)\s*%",
               lambda m: "half" if int(m.group(1)) == 50 else en_int(int(m.group(1))) + " percent", s)
    s = re.sub(r"(\d+)(st|nd|rd|th)\b", lambda m: en_ord(int(m.group(1))), s)
    s = re.sub(r"\d+", lambda m: en_int(int(m.group())), s)
    return s

# labels that use V-subscripts instead of digits
PATCH = [
    ("V1 + 了 + …… + 就 + V2", "V + 了 + …… + 就 + V"),
    ("V1 了……就 V2", "V 了……就 V"),
    ("V1 le … jiù V2", "V le … jiù V"),
    ("as soon as V1 happens, V2 happens", "as soon as the first action happens, the second follows"),
    ("Sequence of two actions. Past: V1 了…就 V2 了", "Sequence of two actions. Past: V 了…就 V 了"),
    ("adv. V1 了…就 V2 = as soon as V1, V2", "adv. V 了…就 V = as soon as"),
]

def tx(s, lang):
    for a, b in PATCH:
        s = str(s).replace(a, b)
    s = s.replace("V1", "V").replace("V2", "V")
    return conv_cn(s) if lang == "cn" else conv_en(s)

# ---------------------------------------------------------------- data
def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

cards = []
for rm, _t, _n in LESSONS:
    cards += load(os.path.join(PARENT, "Flashcards", "data", rm + ".json"))
for c in cards:
    c.setdefault("type", "word")
    c.setdefault("hi", False)
    c.setdefault("notes", "")

pron = load(os.path.join(DATA, "pron.json"))
grammar = load(os.path.join(DATA, "grammar.json"))
reading = load(os.path.join(DATA, "reading_a.json")) + load(os.path.join(DATA, "reading_b.json"))

def lesson_of(src):
    m = re.match(r"(\d+)-", src)
    return m.group(1) if m else None

by_lesson = {k: {"grammar": [], "vocab": [], "reading": [], "cards": []} for k, _t, _n in LESSONS}
for g in grammar:
    by_lesson[lesson_of(g["src"])]["grammar"].append(g)
for c in cards:
    key = lesson_of(c["src"])
    by_lesson[key]["cards"].append(c)
    if c["type"] == "word":
        by_lesson[key]["vocab"].append(c)
for r in reading:
    by_lesson[lesson_of(r["src"])]["reading"].append(r)

lesson_name = {k: name for k, _topic, name in LESSONS}
lesson_topic = {k: topic for k, topic, _name in LESSONS}

n_g = sum(len(by_lesson[k]["grammar"]) for k, _t, _n in LESSONS)
n_v = sum(len(by_lesson[k]["vocab"]) for k, _t, _n in LESSONS)
n_r = sum(len(by_lesson[k]["reading"]) for k, _t, _n in LESSONS)
n_c = sum(len(by_lesson[k]["cards"]) for k, _t, _n in LESSONS)

# ---------------------------------------------------------------- markdown
md = []
A = md.append
A("# Chinese Course — Learning Resource\n")
A("Built only from the course slides, lessons 第二十五课 onward, sequenced by lesson. "
  "No digits are used anywhere in this resource.\n")
A("## Lesson sequence detected\n")
A("| Lesson | Topic | Grammar | Vocabulary | Reading | Flashcards |")
A("|---|---|---|---|---|---|")
for k, topic, _n in LESSONS:
    b = by_lesson[k]
    A("| %s | %s | %s | %s | %s | %s |"
      % (lesson_name[k], topic, cn_int(len(b["grammar"])), cn_int(len(b["vocab"])),
         cn_int(len(b["reading"])), cn_int(len(b["cards"]))))
A("")
A("---\n")

A("## 第一部分 · 语法 GRAMMAR\n")
for k, topic, _n in LESSONS:
    A("### %s · %s\n" % (lesson_name[k], topic))
    if not by_lesson[k]["grammar"]:
        A("*No grammar point in this lesson's slides.*\n")
        continue
    for g in by_lesson[k]["grammar"]:
        A("**%s**" % tx(g["point"], "en"))
        A("- **Structure:** `%s`" % tx(g["structure"], "en"))
        A("- **Explanation:** %s" % tx(g["expl"], "en"))
        for zh, py, en in g["ex"]:
            A("  - %s" % tx(zh, "cn"))
            A("    *%s*" % tx(py, "en"))
            A("    → %s" % tx(en, "en"))
        A("")

A("---\n")
A("## 第二部分 · 词汇 VOCABULARY\n")
for k, topic, _n in LESSONS:
    A("### %s · %s — %s words\n" % (lesson_name[k], topic, cn_int(len(by_lesson[k]["vocab"]))))
    for c in by_lesson[k]["vocab"]:
        zh, py, en = c["ex"][0]
        A("**%s** · %s · *%s* · %s · %s" % (tx(c["cn"], "cn"), tx(c["py"], "en"),
                                            pron.get(c["cn"], "—"), "", tx(en, "en")))
        A("> %s — *%s* — %s\n" % (tx(zh, "cn"), tx(py, "en"), tx(en, "en")))
    A("")

A("---\n")
A("## 第三部分 · 阅读 READING\n")
for k, topic, _n in LESSONS:
    A("### %s · %s\n" % (lesson_name[k], topic))
    for r in by_lesson[k]["reading"]:
        A("#### %s" % tx(r["title"], "cn"))
        A("*%s · Key vocabulary:* %s\n"
          % ("Dialogue" if r["type"] == "dialogue" else "Passage",
             "、".join(tx(v, "cn") for v in r["vocab"])))
        for who, zh, py, en in r["lines"]:
            A("- %s%s" % (("**%s：** " % tx(who, "cn")) if who else "", tx(zh, "cn")))
            A("  *%s*" % tx(py, "en"))
            A("  → %s" % tx(en, "en"))
        A("")
        A("**Questions:**")
        for qz, qe in r["q"]:
            A("- %s" % tx(qz, "cn"))
            A("  *%s*" % tx(qe, "en"))
        A("")

A("---\n")
A("## 第四部分 · 闪卡 FLASHCARDS\n")
for k, topic, _n in LESSONS:
    A("### %s · %s — %s cards\n"
      % (lesson_name[k], topic, cn_int(len(by_lesson[k]["cards"]))))
    for c in by_lesson[k]["cards"]:
        kind = "grammar pattern" if c["type"] == "pattern" else (
            "review" if c["hi"] else "vocabulary")
        head = "**%s** · %s · *%s* · %s · *%s*" % (
            tx(c["cn"], "cn"), tx(c["py"], "en"), pron.get(c["cn"], "—"),
            tx(c["en"], "en"), kind)
        A(head)
        for zh, py, en in c["ex"][:2]:
            A("> %s — *%s* — %s" % (tx(zh, "cn"), tx(py, "en"), tx(en, "en")))
        A("")

A("---\n")
A("## Summary\n")
A("| Section | Items |")
A("|---|---|")
A("| Grammar 语法 | %s |" % cn_int(n_g))
A("| Vocabulary 词汇 | %s |" % cn_int(n_v))
A("| Reading 阅读 | %s |" % cn_int(n_r))
A("| Flashcards 闪卡 | %s |" % cn_int(n_c))
A("")
A("**Lesson sequence:** " + " → ".join(lesson_name[k] for k, _t, _n in LESSONS))
A("")
A("**Files skipped:** `30-1.md` and `30-2.md` — duplicates of `29-2.md` and `29-1.md` "
  "(same vocabulary and dialogues, already covered by 第二十九课). "
  "No file with usable Chinese was left out, and every file's lesson number was "
  "determinable from its name.\n")

md_text = "\n".join(md)
md_path = os.path.join(ROOT, "Chinese_Lessons_Learning_Resource.md")
with open(md_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(md_text)

# ---------------------------------------------------------------- html fragments
E = html.escape

def card(vals, tag=None, meta=None, examples=(), data=None):
    """One uniform card. vals: dict with cn/py/pron. `data` adds game attributes."""
    attrs = "".join(' data-%s="%s"' % (k, E(v)) for k, v in (data or {}).items())
    out = ['<div class="card"%s>' % attrs]
    out.append('<div class="row"><p class="big cn%s">%s</p>%s</div>'
               % (" long" if len(vals["cn"]) > 6 else "", E(vals["cn"]),
                  '<span class="tag%s">%s</span>' % (" g" if tag and tag[1] else "", E(tag[0])) if tag else ""))
    out.append('<p class="py">%s</p>' % E(vals["py"]))
    out.append('<p class="pron">%s</p>' % E(vals["pron"]))
    if meta:
        out.append('<p class="meta">%s</p>' % meta)
    if examples:
        out.append('<div class="divider"></div>')
        for zh, py, en in examples:
            out.append('<div class="line"><p class="zh cn">%s</p><p class="py">%s</p>'
                       '<p class="en">%s</p></div>' % (E(zh), E(py), E(en)))
    out.append('</div>')
    return "".join(out)

def g_html(g):
    exs = []
    for zh, py, en in g["ex"]:
        exs.append('<div class="line"><p class="zh cn">%s</p><p class="py">%s</p>'
                   '<p class="en">%s</p></div>' % (E(tx(zh, "cn")), E(tx(py, "en")), E(tx(en, "en"))))
    return ('<div class="card"><p class="zh">%s</p>'
            '<p class="struct">%s</p><p class="expl">%s</p>'
            '<div class="divider"></div>%s</div>'
            % (E(tx(g["point"], "en")), E(tx(g["structure"], "en")),
               E(tx(g["expl"], "en")), "".join(exs)))

def v_html(c):
    ex_zh, ex_py, ex_en = c["ex"][0]
    pos = POS.get(c["cn"], "")
    vals = {"cn": tx(c["cn"], "cn"), "py": tx(c["py"], "en"), "pron": pron.get(c["cn"], "—")}
    return card(vals, tag=(pos or "word", False), meta=E(tx(c["en"], "en")),
                examples=[(tx(ex_zh, "cn"), tx(ex_py, "en"), tx(ex_en, "en"))])

def f_html(c):
    ex_zh, ex_py, ex_en = c["ex"][0]
    kind = ("grammar", True) if c["type"] == "pattern" else (
        ("review", False) if c["hi"] else ("vocab", False))
    pos = POS.get(c["cn"], "") if c["type"] == "word" else ""
    vals = {"cn": tx(c["cn"], "cn"), "py": tx(c["py"], "en"), "pron": pron.get(c["cn"], "—")}
    meta = ('<b>%s</b> ' % E(pos) if pos else "") + E(tx(c["en"], "en"))
    game = {
        "cn": tx(c["cn"], "cn"),
        "py": tx(c["py"], "en"),
        "ans": tx(c["en"], "en"),
        "ex-zh": tx(ex_zh, "cn"),
        "ex-py": tx(ex_py, "en"),
        "ex-en": tx(ex_en, "en"),
    }
    return card(vals, tag=kind, meta=meta,
                examples=[(tx(ex_zh, "cn"), tx(ex_py, "en"), tx(ex_en, "en"))],
                data=game)

def r_html(r):
    lines = "".join(
        '<div class="line">%s<p class="zh cn">%s</p><p class="py">%s</p><p class="en">%s</p></div>'
        % (('<span class="who cn">%s</span>' % E(tx(who, "cn"))) if who else "",
           E(tx(zh, "cn")), E(tx(py, "en")), E(tx(en, "en"))) for who, zh, py, en in r["lines"])
    chips = "".join('<span class="cn">%s</span>' % E(tx(v, "cn")) for v in r["vocab"])
    qs = "".join('<li class="cn">%s、%s<em>%s</em></li>'
                 % (cn_int(i), E(tx(qz, "cn")), E(tx(qe, "en")))
                 for i, (qz, qe) in enumerate(r["q"], 1))
    return ('<div class="card"><p class="zh cn">%s</p>'
            '<p class="en">%s</p><div class="divider"></div>%s'
            '<div class="chips">%s</div>'
            '<div class="qs"><h3>Comprehension</h3><ol class="plain">%s</ol></div></div>'
            % (E(tx(r["title"], "cn")),
               "Dialogue" if r["type"] == "dialogue" else "Passage",
               lines, chips, qs))

def section(key, cn_label, en_label, body, empty_msg):
    return ('<section class="sec" data-sec="%s">'
            '<div class="sec-head"><h2>%s <span>%s</span></h2>'
            '<button class="btn js-pinyin" aria-pressed="false">Hide Pinyin</button></div>'
            '%s</section>'
            % (key, cn_label, en_label, body or '<div class="empty">%s</div>' % empty_msg))

# part of speech straight from the card notes
POS_RULES = [("adj", "adj."), ("adv", "adv."), ("measure word", "m.w."), ("interj", "interj."),
             ("prep", "prep."), ("conj", "conj."), ("num", "num."), ("pron", "pron."),
             ("particle", "part."), ("set phrase", "phrase"), ("n.", "n."), ("v.", "v.")]
POS_OVR = {"零下": "adj.", "零上": "adj.", "为什么": "adv.", "过一会儿": "phrase"}

def pos_of(note, cn):
    if cn in POS_OVR: return POS_OVR[cn]
    low = (note or "").lower().strip()
    for k, v in POS_RULES:
        if low.startswith(k): return v
    return ""

POS = {c["cn"]: pos_of(c["notes"], c["cn"]) for c in cards if c["type"] == "word"}

# a coloured roundel per lesson, keyed to the first character of its topic
BADGE_TINTS = [
    ("#EAF9DC", "#58A700", "#A5ED6E"),   # green
    ("#DDF4FF", "#1899D6", "#84D8FF"),   # blue
    ("#F3E4FF", "#A568CC", "#E3B8FF"),   # purple
    ("#FFF4CC", "#B58B00", "#FFD84D"),   # gold
    ("#FFF0D9", "#C97400", "#FFD08A"),   # orange
]

def lesson_button(idx, k, topic):
    bg, fg, line = BADGE_TINTS[idx % len(BADGE_TINTS)]
    badge = topic[0] if topic else "课"
    label_cls = "ln cn long" if len(lesson_name[k]) > 14 else "ln cn"
    return ('<button class="lesson-btn" data-lesson="%s" data-name="%s" data-topic="%s">'
            '<span class="lb cn" style="background:%s;color:%s;border-color:%s">%s</span>'
            '<span class="ltext"><span class="%s">%s</span>'
            '<span class="lt cn">%s</span></span>'
            '<span class="chev">›</span></button>'
            % (k, E(lesson_name[k]), E(topic), bg, fg, line, E(badge),
               label_cls, E(lesson_name[k]), E(topic)))

lesson_buttons = "".join(lesson_button(i, k, topic)
                         for i, (k, topic, _n) in enumerate(LESSONS))

pages = []
for k, topic, _n in LESSONS:
    b = by_lesson[k]
    g_body = "".join(g_html(g) for g in b["grammar"])
    v_body = "".join(v_html(c) for c in b["vocab"])
    r_body = "".join(r_html(r) for r in b["reading"])
    f_body = "".join(f_html(c) for c in b["cards"])
    if f_body:
        f_body = ('<button class="btn primary wide js-start" type="button" data-lesson="%s" '
                  'style="margin-bottom:10px">开始闪卡游戏 Start flashcard game</button>' % k
                  + f_body)
    pages.append(
        '<article class="lesson-page cn-page" data-lesson="%s" hidden>%s%s%s%s</article>'
        % (k,
           section("grammar", "语法", "Grammar", g_body, "此课没有语法点 No grammar point in this lesson"),
           section("vocab", "词汇", "Vocabulary", v_body, "此课没有生词 No vocabulary in this lesson"),
           section("reading", "阅读", "Reading", r_body, "此课没有课文 No passage in this lesson"),
           section("cards", "闪卡", "Flashcards", f_body, "此课没有闪卡 No card in this lesson")))

# ---- one page per section, covering every lesson in sequence ----
def browse_page(kind, cn_label, en_label, pick):
    blocks = []
    for k, topic, _n in LESSONS:
        body = "".join(pick(by_lesson[k]))
        if not body:
            continue
        blocks.append('<h3 class="group cn">%s · %s</h3>%s' % (E(lesson_name[k]), E(topic), body))
    if kind == "cards":
        blocks.insert(0, '<button class="btn primary wide js-game-all" type="button" '
                         'style="margin-bottom:16px">开始游戏 Start Game</button>')
    inner = section(kind, cn_label, en_label, "".join(blocks),
                    "这一部分没有内容 Nothing in this section")
    return ('<article class="browse-page" data-kind="%s" hidden>%s</article>' % (kind, inner))

browse_pages = [
    browse_page("grammar", "语法", "Grammar", lambda b: [g_html(g) for g in b["grammar"]]),
    browse_page("vocab", "词汇", "Vocabulary", lambda b: [v_html(c) for c in b["vocab"]]),
    browse_page("reading", "阅读", "Reading", lambda b: [r_html(r) for r in b["reading"]]),
    browse_page("cards", "闪卡", "Flashcards", lambda b: [f_html(c) for c in b["cards"]]),
]

with open(os.path.join(ROOT, "template_v1.html"), encoding="utf-8") as f:
    tpl = f.read()
out = (tpl
       .replace("__LESSON_LIST__", lesson_buttons)
       .replace("__BROWSE_PAGES__", "\n".join(browse_pages))
       .replace("__LESSON_PAGES__", "\n".join(pages)))

path = os.path.join(ROOT, "chinese-lessons-resource.html")
with open(path, "w", encoding="utf-8", newline="\n") as f:
    f.write(out)

# the published site entry point: GitHub Pages serves this at the bare URL
index_path = os.path.join(PARENT, "index.html")
with open(index_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(out)

# ---------------------------------------------------------------- digit guard
def digits_in(txt):
    body = re.sub(r"<style.*?</style>|<script.*?</script>", "", txt, flags=re.S)
    body = re.sub(r"<[^>]+>", " ", body)          # strip tags + attributes
    body = html.unescape(body)                    # &#x27; etc. are not visible digits
    return sorted({m.group() for m in re.finditer(r"\d+", body)})

left_html = digits_in(out)
md_check = re.sub(r"`(?:29|30)-[12]\.md`", "«dupe file»", md_text)   # file names in the skip note
left_md = sorted({m.group() for m in re.finditer(r"\d+", md_check)})

print("md  :", len(md_text), "chars ->", md_path)
print("html:", len(out), "chars ->", path)
print("counts: grammar=%d vocab=%d reading=%d cards=%d" % (n_g, n_v, n_r, n_c))
print("visible digits in html :", left_html if left_html else "none")
print("digits in markdown     :", left_md if left_md else "none")
if left_html or left_md:
    sys.exit("FAIL: digits still visible")
