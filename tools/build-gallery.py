#!/usr/bin/env python3
"""Make small WebP copies of images/photo-* and list them in images/gallery.js.
Run again after adding or removing photos. Needs cwebp and sips (macOS)."""
import json, re, subprocess
from pathlib import Path

images = Path(__file__).resolve().parent.parent / "images"
out = images / "web"
out.mkdir(exist_ok=True)

def size(path):
    text = subprocess.check_output(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)], text=True)
    return tuple(int(re.search(k + r": (\d+)", text).group(1)) for k in ("pixelWidth", "pixelHeight"))

def convert(src, dst, longest, quality):
    w, h = size(src)
    args = ["cwebp", "-quiet", "-q", str(quality)]
    if max(w, h) > longest:
        args += ["-resize", str(longest), "0"] if w >= h else ["-resize", "0", str(longest)]
    subprocess.check_call(args + [str(src), "-o", str(dst)])

photos = []
for p in images.iterdir():
    m = re.fullmatch(r"photo-(\d+)\.(png|jpe?g)", p.name)
    if m:
        photos.append((int(m.group(1)), p))

items, keep = [], set()
for n, src in sorted(photos):
    small, large = out / f"photo-{n}-s.webp", out / f"photo-{n}-l.webp"
    convert(src, small, 720, 78)
    convert(src, large, 2000, 82)
    w, h = size(small)
    items.append({"n": n, "w": w, "h": h})
    keep |= {small.name, large.name}

for old in out.glob("photo-*.webp"):
    if old.name not in keep:
        old.unlink()

(images / "gallery.js").write_text("window.GALLERY = " + json.dumps(items) + ";\n")
print(len(items), "photos")
