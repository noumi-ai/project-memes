# Maintaining Project Memes

Use the reviewed Noumi web gallery as the source for image order, role, title, caption, alt text, and gallery slug. Keep existing slugs stable so links to individual images keep working when copy changes.

When an image changes, update its file in `memes/`, its WebP preview in `previews/`, and the corresponding record in `catalog.json`. The record includes the image dimensions and SHA-256 for both files. Keep the source of reused artwork with the image and record the release decision separately from the source URL.

Run `python3 scripts/build_catalog.py` to regenerate the README, role pages, credits, and `llms.txt`. Run `python3 scripts/build_catalog.py --check` before committing. GitHub Actions uses the same check.

See [Search and AI discovery](docs/search-and-ai-discovery.md) for route ownership, links, and measurement.
