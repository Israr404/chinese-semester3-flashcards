"""Build the 汉步 Hanbu app.

Outputs two copies from one source:
  Resource/hanbu-app.html  — the plain single-file app (open from disk, share)
  hanbu/index.html         — the installable PWA at a clean URL, with
                             manifest.webmanifest, sw.js and icons alongside
"""
import json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(ROOT)
DATA = os.path.join(ROOT, "data")

sys.path.insert(0, ROOT)
import build_v2 as course          # lesson metadata + data normalisation

payload = json.dumps({"lessons": course.DATA_OBJ["lessons"]},
                     ensure_ascii=False, separators=(",", ":"))

css = open(os.path.join(ROOT, "app", "style.css"), encoding="utf-8").read()
js = open(os.path.join(ROOT, "app", "app.js"), encoding="utf-8").read().replace("__DATA__", payload)

PWA_HEAD = """<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Hanbu">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
"""

PWA_REG = """<script>
  if ('serviceWorker' in navigator && location.protocol.indexOf('http') === 0) {
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('sw.js').catch(function () {});
    });
  }
</script>
"""

def page(pwa):
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#FFFFFF">
<meta name="description" content="汉步 Hanbu — a playful Chinese learning app built from the Semester 3 class slides.">
{PWA_HEAD if pwa else ""}<title>汉步 Hanbu — Learn Chinese</title>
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
{PWA_REG if pwa else ""}</body>
</html>
"""

# ---------------------------------------------------------------- plain copy
plain_path = os.path.join(ROOT, "hanbu-app.html")
plain = page(False)
with open(plain_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(plain)

# ---------------------------------------------------------------- PWA copy
pwa_dir = os.path.join(PARENT, "hanbu")
os.makedirs(pwa_dir, exist_ok=True)
with open(os.path.join(pwa_dir, "index.html"), "w", encoding="utf-8", newline="\n") as f:
    f.write(page(True))
shutil.copy(os.path.join(ROOT, "app", "manifest.webmanifest"),
            os.path.join(pwa_dir, "manifest.webmanifest"))
shutil.copy(os.path.join(ROOT, "app", "sw.js"), os.path.join(pwa_dir, "sw.js"))
for icon in ("icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"):
    shutil.copy(os.path.join(ROOT, "icons", icon), os.path.join(pwa_dir, icon))

external = re.findall(r"https?://(?!www\.w3\.org)", plain)
print("plain :", plain_path, len(plain), "chars")
print("pwa   :", os.path.join(pwa_dir, "index.html"), os.path.getsize(os.path.join(pwa_dir, "index.html")), "bytes")
print("assets:", sorted(os.listdir(pwa_dir)))
print("lessons:", len(course.DATA_OBJ["lessons"]),
      "| cards:", sum(len(l["c"]) for l in course.DATA_OBJ["lessons"]))
print("external refs:", external if external else "none")
