"""Generate the PWA icons for 汉步 Hanbu (no external assets)."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "icons")
os.makedirs(OUT, exist_ok=True)

GREEN = (88, 204, 2)
GREEN_DARK = (70, 163, 2)
WHITE = (255, 255, 255)

def font(size):
    for path, index in [
        (r"C:\Windows\Fonts\msyhbd.ttc", 0),
        (r"C:\Windows\Fonts\msyh.ttc", 0),
        (r"C:\Windows\Fonts\simhei.ttf", 0),
    ]:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size, index=index)
            except Exception:
                continue
    return ImageFont.load_default()

def make(size, name, pad_ratio=0.0, radius_ratio=0.22, glyph="汉", caption=False):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = int(size * pad_ratio)
    box = [pad, pad, size - pad, size - pad]
    d.rounded_rectangle(box, radius=int(size * radius_ratio), fill=GREEN)
    # subtle bottom edge, like the app's buttons
    d.rounded_rectangle([pad, size - pad - int(size * 0.06), size - pad, size - pad],
                        radius=int(size * radius_ratio), fill=GREEN_DARK)
    # glyph
    gsize = int((size - 2 * pad) * (0.62 if caption else 0.66))
    f = font(gsize)
    bbox = d.textbbox((0, 0), glyph, font=f)
    gw, gh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    gy = (size - gh) / 2 - bbox[1] - (size * 0.06 if caption else 0)
    d.text(((size - gw) / 2 - bbox[0], gy), glyph, font=f, fill=WHITE)
    if caption:
        cf = font(int(size * 0.085))
        text = "HANBU"
        cb = d.textbbox((0, 0), text, font=cf)
        d.text(((size - (cb[2] - cb[0])) / 2 - cb[0], size * 0.74), text, font=cf, fill=WHITE)
    path = os.path.join(OUT, name)
    img.save(path, "PNG")
    print("wrote", os.path.normpath(path), f"({size}x{size})")

make(192, "icon-192.png", glyph="汉")
make(512, "icon-512.png", glyph="汉")
make(180, "apple-touch-icon.png", glyph="汉", caption=True, radius_ratio=0.2)
# maskable variant: glyph kept inside the safe zone
make(512, "icon-maskable-512.png", pad_ratio=0.10, radius_ratio=0.5, glyph="汉")
