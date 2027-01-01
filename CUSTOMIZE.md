# Customize your profile

## Edit the introduction

1. Open `README.md` on GitHub and click the pencil icon.
2. Find the comment `EDIT ABOUT ME`. Replace the sentence in the next `<p>...</p>` block with your own words.
3. Open **Preview** to check the text, then commit your changes.

## Change the visual design

- `assets/darkjack-cover.gif`: animated manga artwork in the cover panel. Replace the file or change the image path in `README.md`.
- `assets/focus.svg`: animated interest labels. Keep the `viewBox` and edit the visible `<text>` elements and its `<title>`.
- `assets/manga-divider.svg`: decorative separators.
- `assets/technology.svg`: technology labels. Update the text and the image's `alt` in `README.md` together.
- `assets/activity.svg`: generated contribution calendar; changes made directly to this file will be replaced when the workflow runs.

The palette is black and graphite (`#090909`, `#201D29`), off-white (`#E5E5E5`), violet (`#8064B5`, `#B58EE8`) and crimson (`#A51D35`).

## Refresh the contribution calendar

The calendar initially uses a snapshot of the public profile. The workflow **Refresh contribution calendar** builds a new SVG once a week from GitHub's contribution data, with no personal access token required. You can also run it on the default branch from **Actions → Refresh contribution calendar → Run workflow**. Repository Actions must be enabled and its `GITHUB_TOKEN` must be allowed to write repository contents.

## Change projects

Edit the links and descriptions under `Selected work`. Keep links to the actual repositories, and describe forks and work in progress as such.
