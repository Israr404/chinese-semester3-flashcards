"""v2 build: tabbed, tap-to-reveal study app with flip-card practice.

Produces one self-contained HTML file. All rendered text is digit-free:
Chinese numerals in Chinese strings, English number words in translations.
"""
import json, os, re, html, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(ROOT)
DATA = os.path.join(ROOT, "data")

# ---------------------------------------------------------------- lessons
LESSONS = [
    ("25", "天气与比较 · Weather & comparison", "第二十五课"),
    ("26", "菜与味道 · Food & taste", "第二十六课"),
    ("27", "城市与气候 · Travel, cities & climate", "第二十七课"),
    ("28", "秋天与计划 · Autumn, plans & cameras", "第二十八课"),
    ("29", "打电话与过去的事 · Phone calls and past events", "第二十九课"),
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
    special = {1: "first", 2: "second", 3: "third", 5: "fifth", 8: "eighth", 9: "ninth",
               12: "twelfth"}
    if n in special: return special[n]
    if n < 20:       return en_int(n) + "th"
    t, o = divmod(n, 10)
    return EN_TENS[t][:-1] + "ieth" if o == 0 else EN_TENS[t] + "-" + en_ord(o)

def conv_cn(s):
    s = str(s).replace("℃", "摄氏度")
    s = re.sub(r"(\d+)\s*%", lambda m: "百分之" + cn_int(int(m.group(1))), s)
    return re.sub(r"\d+", lambda m: cn_int(int(m.group())), s)

def conv_en(s):
    s = str(s).replace("℃", " degrees Celsius")
    s = re.sub(r"(\d+)\s*%",
               lambda m: "half" if int(m.group(1)) == 50 else en_int(int(m.group(1))) + " percent", s)
    s = re.sub(r"(\d+)(st|nd|rd|th)\b", lambda m: en_ord(int(m.group(1))), s)
    return re.sub(r"\d+", lambda m: en_int(int(m.group())), s)

PATCH = [
    ("V1 + 了 + …… + 就 + V2", "V + 了 + …… + 就 + V"),
    ("V1 了……就 V2", "V 了……就 V"),
    ("V1 le … jiù V2", "V le … jiù V"),
    ("as soon as V1 happens, V2 happens", "as soon as the first action happens, the second follows"),
    ("Sequence of two actions. Past: V1 了…就 V2 了", "Sequence of two actions. Past: V 了…就 V 了"),
    ("adv. V1 了…就 V2 = as soon as V1, V2", "adv. V 了…就 V = as soon as"),
]

def tx(s, lang):
    s = str(s)
    for a, b in PATCH:
        s = s.replace(a, b)
    s = s.replace("V1", "V").replace("V2", "V")
    return conv_cn(s) if lang == "cn" else conv_en(s)

# part of speech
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

# ---------------------------------------------------------------- load + group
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
    return m.group(1)

by = {k: {"g": [], "c": [], "r": []} for k, _t, _n in LESSONS}
for g in grammar:
    by[lesson_of(g["src"])]["g"].append(g)
for c in cards:
    by[lesson_of(c["src"])]["c"].append(c)
for r in reading:
    by[lesson_of(r["src"])]["r"].append(r)

# ---------------------------------------------------------------- DATA
lessons = []
for key, desc, name in LESSONS:
    b = by[key]
    lesson_cards = []
    for c in b["c"]:
        ex = c["ex"][0]
        item = {
            "c": tx(c["cn"], "cn"),
            "p": tx(c["py"], "en"),
            "r": pron.get(c["cn"], "—"),
            "m": tx(c["en"], "en"),
            "k": pos_of(c["notes"], c["cn"]) if c["type"] == "word" else "grammar pattern",
            "e": [tx(ex[0], "cn"), tx(ex[1], "en"), tx(ex[2], "en")],
            "t": "pattern" if c["type"] == "pattern" else "word",
        }
        if c["hi"]:
            item["h"] = True
        lesson_cards.append(item)

    gs = []
    for g in b["g"]:
        gs.append({
            "p": tx(g["point"], "en"),
            "s": tx(g["structure"], "en"),
            "x": tx(g["expl"], "en"),
            "e": [[tx(zh, "cn"), tx(py, "en"), tx(en, "en")] for zh, py, en in g["ex"]],
        })

    rs = []
    for r in b["r"]:
        rs.append({
            "t": tx(r["title"], "cn"),
            "k": "Dialogue" if r["type"] == "dialogue" else "Passage",
            "v": [tx(v, "cn") for v in r["vocab"]],
            "l": [[tx(w, "cn"), tx(zh, "cn"), tx(py, "en"), tx(en, "en")]
                  for w, zh, py, en in r["lines"]],
            "q": [[tx(qz, "cn"), tx(qe, "en")] for qz, qe in r["q"]],
        })

    lessons.append({
        "n": name,
        "d": tx(desc, "cn"),
        "g": gs,
        "c": lesson_cards,
        "r": rs,
    })

DATA_OBJ = {"lessons": lessons}

# ---------------------------------------------------------------- guard: no digits in any rendered string
def scan_digits(node, path="data"):
    bad = []
    if isinstance(node, str):
        if re.search(r"\d", node):
            bad.append((path, node))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            bad += scan_digits(v, path + "[%d]" % i)
    elif isinstance(node, dict):
        for k, v in node.items():
            bad += scan_digits(v, path + "." + k)
    return bad

bad = scan_digits(DATA_OBJ)
if bad:
    for p, s in bad[:10]:
        print("DIGIT:", p, "->", s)
    sys.exit("FAIL: digit in data")

# ---------------------------------------------------------------- write html
payload = json.dumps(DATA_OBJ, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
with open(os.path.join(ROOT, "template_v2.html"), encoding="utf-8") as f:
    tpl = f.read()
out = tpl.replace("__DATA__", payload)

# guard: no digits visible in the rendered text of the shell
body = re.sub(r"<style.*?</style>|<script.*?</script>", "", out, flags=re.S)
body = html.unescape(re.sub(r"<[^>]+>", " ", body))
left = sorted({m.group() for m in re.finditer(r"\d+", body)})

path = os.path.join(ROOT, "chinese-lessons-app.html")
with open(path, "w", encoding="utf-8", newline="\n") as f:
    f.write(out)

# NOTE: the repo-root index.html (the published entry point) is generated by
# build_v1.py, which carries the UI we ship. Rebuilding this older tabbed
# variant must not touch the live site.
print("html:", len(out), "chars ->", path)
print("lessons:", len(lessons),
      "| grammar:", sum(len(l["g"]) for l in lessons),
      "| words:", sum(len(l["c"]) for l in lessons),
      "| passages:", sum(len(l["r"]) for l in lessons))
print("visible digits in shell:", left if left else "none")
