# SVG-only neon profile

The GitHub profile is presented as one self-contained animated SVG. The README itself contains only the image embed; the visual contains all profile information, project cards and clickable links.

## Visual direction

- Midnight navy background with electric cyan, ultraviolet, hot magenta and signal-green accents.
- Neon-framed panels, pixel-inspired geometry, orbit rings, scan beam, moving highlights and blinking status indicators.
- One continuous vertical dashboard with hero, technical stack, featured projects, engineering principles and contact links.
- Vector-only artwork: no GIF or PNG is used by the profile README.

## Motion and compatibility

The SVG uses native SVG SMIL animation elements. GitHub's sanitization/rendering behavior can vary; if an animation is not played in a particular viewer, the same SVG still renders as a static vector composition. No scripts, external images or embedded HTML are required.

## Source of truth

- `profile.svg`: complete profile artwork and all visible copy.
- `README.md`: only the centered `profile.svg` image.
- `tools/validate.py`: verifies SVG XML, animation presence and the image-only README policy.

When changing profile details, edit the text and links directly in `profile.svg`. Do not add prose or additional images to README.
