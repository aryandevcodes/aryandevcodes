# Neon profile redesign

The profile uses a dark midnight canvas with electric cyan, ultraviolet, hot magenta and signal-green accents. Animated GIFs carry the visual motion; static SVG/PNG artwork remains available as a fallback and source format.

## Visual hierarchy

1. Animated hero and contact actions.
2. Plain-text role summary and engineering focus.
3. Animated technology and project showcases.
4. Live GitHub activity and verified milestones.
5. Animated footer and direct profile links.

## Motion principles

- GIF loops target approximately three seconds with 36 frames at 83 ms each.
- Motion should reinforce the pixel-art identity, not obscure project names or technical descriptions.
- Keep the profile understandable when images fail to load: meaningful alt text and equivalent Markdown text are required.
- Do not claim that GitHub README markdown can automatically honor operating-system reduced-motion preferences. Offer static artwork links instead.

## Source of truth

Edit `tools/pixel.py` for colors and `tools/build.py` for layouts and scenes. Run the build and validator locally before publishing. The artwork workflow regenerates assets when those source files change on the profile branch.
