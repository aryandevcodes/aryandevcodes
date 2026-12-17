#!/usr/bin/env python3
"""Validate SVG, GIF and PNG assets and local README image references."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ERRORS = []
UNSUPPORTED_SVG = re.compile(r"<(script|style|foreignObject|animate|filter)\b", re.IGNORECASE)

for path in ROOT.rglob("*.svg"):
    try:
        source = path.read_text(encoding="utf-8")
        ET.fromstring(source)
        if UNSUPPORTED_SVG.search(source):
            ERRORS.append(f"{path.relative_to(ROOT)}: unsupported SVG element")
    except (ET.ParseError, OSError, UnicodeError) as error:
        ERRORS.append(f"{path.relative_to(ROOT)}: invalid SVG: {error}")

for path in ROOT.rglob("*.gif"):
    try:
        with Image.open(path) as image:
            for frame in range(image.n_frames):
                image.seek(frame)
                image.load()
            print(f"gif {path.relative_to(ROOT)}: {image.size}, {image.n_frames} frames, "
                  f"loop={image.info.get('loop')}, {path.stat().st_size // 1024} KB")
    except (OSError, ValueError) as error:
        ERRORS.append(f"{path.relative_to(ROOT)}: invalid GIF: {error}")

for path in ROOT.rglob("*.png"):
    try:
        with Image.open(path) as image:
            image.verify()
    except (OSError, ValueError) as error:
        ERRORS.append(f"{path.relative_to(ROOT)}: invalid PNG: {error}")

readme = ROOT / "README.md"
references = re.findall(r'(?:src|srcset)="(\./[^"]+)"', readme.read_text(encoding="utf-8"))
ERRORS.extend(f"missing README asset: {ref}" for ref in references if not (ROOT / ref).is_file())
gif_size = sum((ROOT / ref).stat().st_size for ref in set(references)
               if ref.endswith(".gif") and (ROOT / ref).is_file())
asset_files = [path for path in (ROOT / "assets").rglob("*") if path.is_file()]
print(f"{len(references)} README references; animated payload {gif_size // 1024} KB")
print(f"All assets: {sum(p.stat().st_size for p in asset_files) // 1024} KB")
print("Largest assets:")
for path in sorted(asset_files, key=lambda item: item.stat().st_size, reverse=True)[:10]:
    print(f"  {path.relative_to(ROOT)}: {path.stat().st_size // 1024} KB")

if ERRORS:
    print("\n".join(ERRORS), file=sys.stderr)
    sys.exit(1)
print("OK: no problems found")
