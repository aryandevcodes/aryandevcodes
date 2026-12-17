# Asset guide

## Profile entry point

The GitHub profile README is intentionally image-only: it embeds exactly one file, `profile.svg`. There is no Markdown biography, table, badge collection or text section outside that SVG.

## Main SVG

- `profile.svg` is the complete profile composition: animated hero identity, skills, featured projects, engineering focus and clickable social links.
- The SVG uses vector shapes, gradients, patterns and SMIL animation. All profile copy and links are part of the artwork itself.
- Keep project descriptions, technologies and external URLs accurate when editing the SVG.
- The README must remain a single centered image embed.

## Retained source artwork

The `assets/**/*.svg` files and the root-level section SVGs are retained as reusable source components and earlier artwork. They are not embedded by the README. Previous GIF exports and the old full-README preview have been removed.

## Validation

Run:

```bash
python3 tools/validate.py
```

The validator parses every SVG, rejects executable/embedded content, checks that README contains only the centered `profile.svg` image, and confirms the main SVG contains animated elements.
