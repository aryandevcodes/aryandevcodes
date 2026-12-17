# Profile maintenance

The repository's GitHub profile is intentionally a single animated SVG.

## Edit the profile

1. Open `profile.svg`.
2. Update the SVG text, project cards or links in the artwork.
3. Keep the README as one centered image embed pointing to `profile.svg`.
4. Run the validation script.

```bash
python3 tools/validate.py
```

## GitHub Actions

The `Validate SVG-only profile` workflow parses SVG files and enforces the README image-only rule on pushes and pull requests. The existing profile data and unit-test workflows remain separate from the visual entry point.

## Compatibility

The artwork uses native SVG animation. Viewers that suppress SVG animation will still display the complete static composition. No GIF, external image or script is required to render the profile.
