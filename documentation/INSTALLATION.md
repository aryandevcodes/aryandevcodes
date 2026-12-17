# Installation and maintenance

This repository is the GitHub profile README for `aryandevcodes`.

## Local setup

```bash
git clone https://github.com/aryandevcodes/aryandevcodes.git
cd aryandevcodes
python -m pip install -r requirements.txt
```

## Regenerate the artwork

Edit `tools/pixel.py` for the shared palette and `tools/build.py` for layout, animation and project scenes.

```bash
python3 tools/build.py
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

The build script regenerates the artwork under `assets/`. Review the generated images and the README before committing them.

## Live GitHub data

The `Refresh live GitHub profile data` workflow updates GitHub-backed labels and contribution data. It uses the repository-provided `GITHUB_TOKEN`; no personal access token should be committed to the repository.

1. Open **Settings → Actions → General → Workflow permissions**.
2. Allow read/write permissions if the workflow is expected to commit refreshed SVGs.
3. Run the workflow manually once from the Actions tab, then inspect the generated diff.
4. Scheduled refreshes run daily while GitHub Actions schedules are active.

If a refresh fails, inspect the workflow log before changing generated artwork by hand.

## Rendering and accessibility

- Check the README on GitHub in both light and dark themes and at mobile width.
- Animated GIFs are the primary presentation. Users who prefer less motion can pause animated images in GitHub accessibility settings or open the linked static hero image.
- Keep descriptive alt text and equivalent text summaries for project names, technologies and achievements.
- SVG source assets are intentionally static; motion belongs in GIF exports.
- Do not use unverified employment titles, locations, metrics or project claims in the profile.
