#!/usr/bin/env python3
"""Put your portrait into every scene.  python3 tools/apply_portrait.py my-pixel-portrait.png

The original image is preserved for the full-resolution avatar SVG. Generated
scenes scale it down to their pixel-art portrait slot.
"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageOps

if len(sys.argv) != 2:
    sys.exit(__doc__)
root = Path(__file__).resolve().parent.parent
img = ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB")
destination = root / "assets/character/portrait.png"
with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=".png", delete=False) as temporary:
    temporary_path = Path(temporary.name)
try:
    img.save(temporary_path, format="PNG")
    temporary_path.replace(destination)
finally:
    temporary_path.unlink(missing_ok=True)

subprocess.run([sys.executable, str(root / "tools/build.py")], check=True)
