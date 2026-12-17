#!/usr/bin/env python3
"""Validate SVG XML, embedded animation elements and README image-only policy."""
import re, sys, xml.etree.ElementTree as ET
from pathlib import Path

root = Path(__file__).resolve().parent.parent
errors = []
svg_files = list(root.rglob("*.svg"))
for path in svg_files:
    try:
        tree = ET.parse(path)
    except ET.ParseError as exc:
        errors.append(f"{path.relative_to(root)}: invalid SVG XML: {exc}")
        continue
    for node in tree.iter():
        tag = node.tag.rsplit("}", 1)[-1]
        if tag in {"script", "foreignObject", "iframe", "object", "embed"}:
            errors.append(f"{path.relative_to(root)}: disallowed element <{tag}>")
readme = (root / "README.md").read_text(encoding="utf-8").strip()
if not re.fullmatch(r'<div align="center"><img src="./profile\.svg" width="100%" alt="[^"]+" /></div>', readme):
    errors.append("README.md must contain only the centered profile.svg image")
profile = root / "profile.svg"
if profile.exists():
    svg = ET.parse(profile).getroot()
    if svg.attrib.get("viewBox") != "0 0 1200 1740":
        errors.append("profile.svg: unexpected viewBox")
    animations = sum(1 for n in svg.iter() if n.tag.rsplit("}", 1)[-1] in {"animate", "animateTransform", "animateMotion"})
    if animations < 12:
        errors.append(f"profile.svg: expected rich motion, found {animations} animation nodes")
print(f"Checked {len(svg_files)} SVG files.")
print("\n".join(errors) if errors else "OK: README is SVG-only; profile SVG is valid and animated.")
sys.exit(bool(errors))
