# Asset guide

The profile is designed around the original neon pixel-art system. Keep the animated GIFs as the primary visual layer and retain the static SVG/PNG versions as lightweight alternatives and source assets.

## Asset map

| Profile section | Animated artwork | Static/source alternative |
|---|---|---|
| Hero | `assets/hero/hero.gif` | `assets/hero/hero-static.png`, `assets/hero/hero.svg` |
| Developer identity | `assets/sections/player-profile.gif` | `assets/sections/player-profile.svg` |
| Engineering divider | `assets/sections/engineering.gif` | `assets/sections/engineering.svg` |
| Technology stack | `assets/sections/tech-arsenal.gif` | `assets/sections/tech-arsenal.svg` |
| Section transition | `assets/sections/section-divider.gif` | `assets/sections/section-divider.svg` |
| Projects | `assets/projects/*.gif` | matching `assets/projects/*.svg` |
| Footer | `assets/footer/footer.gif` | `assets/footer/footer.svg` |
| Link buttons | — | `assets/footer/btn-*.svg` |
| Live metrics | — | `activity.svg`, `assets/stats/dashboard.svg` |

## Build and animation settings

- Palette and bitmap font: `tools/pixel.py`.
- Artwork generation: `tools/build.py`.
- Canvas: 440 logical pixels, exported at 2× resolution.
- Animation target: 36 frames at 83 ms per frame (approximately 3 seconds per seamless loop).
- Motion is encoded in GIFs. SVG assets remain static for predictable rendering on GitHub.
- Keep meaningful project details, links and key facts in README text as well as image alt text. Images should enhance the profile, not carry its only useful information.

Regenerate artwork after changing the palette or frame timing:

```bash
python -m pip install -r requirements.txt
python3 tools/build.py
python3 tools/validate.py
```

## Accuracy notes

- The Double Ledger card describes the payment/ledger project as a system focused on double-entry accounting, idempotency and secure APIs.
- Syncora is described using its collaboration features and its published React/Ably/ZegoCloud stack. Do not add Kafka to its public stack unless the repository has been updated to include it.
- RAG Chatbot is presented as an exploration/learning build, not as a production deployment.
- Update README copy and alt text whenever project scope, links or technologies change.
