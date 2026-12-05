"""Build the 汉步 Hanbu app: one self-contained HTML file.

Sources of content: the study data already derived from the class slides
(Flashcards/data + Resource/data), so the app teaches the real course.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(ROOT)
DATA = os.path.join(ROOT, "data")

# ---------------------------------------------------------------- reuse the course build
sys.path.insert(0, ROOT)
import build_v2 as course          # same lesson metadata + data normalisation

payload = json.dumps({"lessons": course.DATA_OBJ["lessons"]},
                     ensure_ascii=False, separators=(",", ":"))

css = open(os.path.join(ROOT, "app", "style.css"), encoding="utf-8").read()
js = open(os.path.join(ROOT, "app", "app.js"), encoding="utf-8").read().replace("__DATA__", payload)

html = f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#FFFFFF">
<meta name="description" content="汉步 Hanbu — a playful Chinese learning app built from the Semester 3 class slides.">
<title>汉步 Hanbu — Learn Chinese</title>
<style>
{css}
</style>
</head>
<body>
<div class="shell">
  <main id="app"></main>
  <nav class="nav" id="nav" aria-label="Main"></nav>
</div>
<div class="toasts" id="toasts" aria-live="polite"></div>
<script>
{js}
</script>
</body>
</html>
"""

out = os.path.join(ROOT, "hanbu-app.html")
with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(html)

external = re.findall(r"https?://(?!www\.w3\.org)", html)
print("wrote", out, len(html), "chars")
print("lessons:", len(course.DATA_OBJ["lessons"]),
      "| cards:", sum(len(l["c"]) for l in course.DATA_OBJ["lessons"]))
print("external refs:", external if external else "none")
