"""Generate the GitHub catalogue from the reviewed Noumi gallery snapshot."""

import argparse
from collections import defaultdict
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import struct
from urllib.parse import urlencode, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = "https://noumi.ai/resources"
REPOSITORY = "https://github.com/noumi-ai/project-memes"
RESOURCES = "https://github.com/noumi-ai/presales-resources"
SKILLS = "https://github.com/noumi-ai/presales-skills"
OPENING_PAIR = ("small-custom-migration", "bid-manager-friday-tender")
ROLE_HIGHLIGHTS = {
    "presales": ("sso-lost-visitor-claim", "two-links-one-trench"),
    "bid": ("scoring-bid-shift", "portal-filename-spaces"),
    "ba": ("workshop-empty-chair", "spiderman-brd-swimlane"),
    "pm": ("every-milestone-red", "failover-pass-green"),
    "cross-role": ("meeting-search", "dashboard-manual-feed"),
}
RELATED = {
    "presales": ("Prepare a customer demo", "demo-storytelling"),
    "bid": ("Review RFP requirements and evidence", "rfp-security-compliance"),
    "ba": ("Plan a discovery and requirements workshop", "discovery-qualification"),
    "pm": ("Prepare a statement of work and delivery handoff", "proposal-sow-handoff"),
    "cross-role": ("Browse client-facing templates and workflows", ""),
}


def markdown(value):
    normalized = " ".join(value.split())
    return re.sub(r"([\\`*_[\]<>|])", r"\\\1", normalized)


def resource_url(path, placement):
    url = f"{LIBRARY}/{path}" if path else LIBRARY
    query = urlencode({
        "utm_source": "github-project-memes",
        "utm_medium": "referral",
        "utm_campaign": "project-memes",
        "utm_content": placement,
    })
    return f"{url}?{query}"


def image_row(entries, prefix):
    images = []
    ratios = [entry["width"] / entry["height"] for entry in entries]
    if len(entries) == 1:
        widths = [48]
    else:
        # Share a row height while allowing for the space between links.
        first = round(97 * ratios[0] / sum(ratios))
        widths = [first, 97 - first]
    for entry, width in zip(entries, widths):
        alt = escape(entry["alt"], quote=True)
        images.append(
            f'  <a href="{prefix}{entry["image"]}"><img src="{prefix}{entry["preview"]}" '
            f'width="{width}%" alt="{alt}"></a>'
        )
    return "<p>\n" + "\n".join(images) + "\n</p>"


def caption(entry, prefix):
    title = markdown(entry["title"])
    return f'- [{title}]({prefix}{entry["image"]}) · {markdown(entry["hook"])}'


def validate(catalogue):
    categories = {category["key"]: category for category in catalogue["categories"] if category["slug"]}
    if set(categories) != RELATED.keys() or len({c["slug"] for c in categories.values()}) != len(categories):
        raise ValueError("Expected five distinct roles")

    seen = defaultdict(set)
    expected_paths = set()
    groups = {role: [] for role in categories}
    for entry in catalogue["entries"]:
        category = categories[entry["role"]]["slug"]
        slug = entry["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"Invalid slug: {slug}")
        for field in ("id", "slug", "imageSha256"):
            value = entry[field]
            if value in seen[field]:
                raise ValueError(f"Duplicate {field}: {value}")
            seen[field].add(value)
        for field in ("title", "hook", "alt"):
            if not entry[field].strip():
                raise ValueError(f"Missing {field}: {slug}")
        if entry["image"] != f"memes/{category}/{slug}.png":
            raise ValueError(f"Unexpected PNG path: {slug}")
        if entry["preview"] != f"previews/{category}/{slug}-360.webp":
            raise ValueError(f"Unexpected preview path: {slug}")
        for field in ("image", "preview"):
            path = entry[field]
            expected_paths.add(path)
            data = (ROOT / path).read_bytes()
            if sha256(data).hexdigest() != entry[field + "Sha256"]:
                raise ValueError(f"Checksum mismatch: {path}")
            if field == "image":
                if data[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", data[16:24]) != (entry["width"], entry["height"]):
                    raise ValueError(f"Invalid PNG dimensions: {path}")
            elif data[:4] != b"RIFF" or data[8:12] != b"WEBP":
                raise ValueError(f"Invalid WebP: {path}")
        source = entry["source"]
        if not source["name"].strip() or source["releaseStatus"] not in {"review-required", "cleared"}:
            raise ValueError(f"Missing source or review status: {slug}")
        if any(urlsplit(url).scheme != "https" or not urlsplit(url).hostname for url in source["urls"]):
            raise ValueError(f"Invalid source URL: {slug}")
        groups[entry["role"]].append(entry)

    existing_paths = {str(path.relative_to(ROOT)) for folder in ("memes", "previews")
                      for path in (ROOT / folder).rglob("*") if path.is_file()}
    if existing_paths != expected_paths:
        raise ValueError(f"Unexpected files: {sorted(existing_paths - expected_paths)}")
    if any(not entries for entries in groups.values()):
        raise ValueError("Each category must contain entries")
    return categories, groups


def make_readme(catalogue, categories, groups):
    entries = {entry["slug"]: entry for entry in catalogue["entries"]}
    lines = [
        '<img src="assets/project-memes-banner.png" width="100%" alt="">',
        "",
        "# Project Memes for Client-Facing Teams",
        "",
        f"{len(entries)} workplace memes about live demos, RFP deadlines, thorny requirements, and go-live plans. "
        "Pick a role to see the full collection or click any image to open the original PNG.",
        "",
        "## Find memes by role",
        "",
        " · ".join(
            f"[{markdown(category['heading'])}](#{category['heading'].lower().replace(' & ', '--').replace(' ', '-')}-memes)"
            for category in categories.values()
        ),
        "",
        *gallery_rows([entries[slug] for slug in OPENING_PAIR], ""),
        f"[Find free templates for the real project on Noumi]({resource_url('', 'readme-featured')})",
        "",
    ]
    for role, category in categories.items():
        highlights = [entries[slug] for slug in ROLE_HIGHLIGHTS[role]]
        if any(entry["role"] != role for entry in highlights):
            raise ValueError(f"Homepage highlight assigned to the wrong role: {role}")
        heading = f"{category['heading']} Memes"
        lines.extend([
            f"## {heading}",
            "",
            markdown(category["description"]),
            "",
            *gallery_rows(highlights, ""),
            f"[Browse all {len(groups[role])}](docs/{category['slug']}.md)",
            "",
        ])
    lines.extend([
        "## Free templates and workflows from Noumi",
        "",
        "Noumi is LangCore’s AI workspace for teams that scope, sell, and deliver complex client projects.",
        "",
        f"- [Free templates for demos, proposals, and client handoffs]({resource_url('', 'readme-library')})",
        f"- [Browse AI skills and worked examples on Noumi]({resource_url('ai-skills', 'readme-ai-skills')})",
        f"- [Installable presales AI agent skills]({SKILLS}) · [Presales resources on GitHub]({RESOURCES})",
        "",
        "[Image credits and permissions](CREDITS.md) · [Machine-readable catalogue](catalog.json)",
        "",
    ])
    return "\n".join(lines)


def gallery_rows(entries, prefix):
    lines = []
    for index in range(0, len(entries), 2):
        pair = entries[index:index + 2]
        lines.extend([image_row(pair, prefix), "", *(caption(entry, prefix) for entry in pair), ""])
    return lines


def make_category(category, entries):
    role = category["key"]
    slug = category["slug"]
    resource_label, resource_path = RELATED[role]
    featured = set(ROLE_HIGHLIGHTS[role])
    picks = [entry for entry in entries if entry["slug"] in featured]
    rest = [entry for entry in entries if entry["slug"] not in featured]
    return "\n".join([
        f"# {category['seoTitle']}",
        "",
        f"{category['description']} Browse {len(entries)} images in this collection and select any preview for the original PNG.",
        "",
        "[All Project Memes](../README.md#find-memes-by-role) · [Full gallery](#full-gallery)",
        "",
        "## Featured memes",
        "",
        *gallery_rows(picks, "../"),
        f"[{resource_label} on Noumi]({resource_url(resource_path, 'role-' + slug)})",
        "",
        "## Full gallery",
        "",
        *gallery_rows(rest, "../"),
        "[Back to all roles](../README.md#find-memes-by-role) · [Image credits](../CREDITS.md)",
        "",
    ])


def make_credits(categories, groups):
    lines = [
        "# Image credits and permissions",
        "",
        f"This register identifies the source recorded for each of the {sum(map(len, groups.values()))} images. "
        "A link documents the source of an image or template. The release status records whether the image "
        "has been cleared for public distribution. The finished PNG and its source may have different rights holders.",
        "",
    ]
    for role, entries in groups.items():
        category = categories[role]
        lines.extend([
            f"## {category['heading']} Memes",
            "",
            "| Image | Source record | Release status |",
            "| --- | --- | --- |",
        ])
        for entry in entries:
            source = entry["source"]
            references = " · ".join(f'<a href="{escape(url, quote=True)}">Source {number}</a>'
                                    for number, url in enumerate(source["urls"], 1))
            credit = " · ".join(filter(None, (markdown(source["name"]), references)))
            status = "Cleared" if source["releaseStatus"] == "cleared" else "Review required"
            lines.append(f"| [{markdown(entry['title'])}]({entry['image']}) | {credit} | {status} |")
        lines.append("")
    return "\n".join(lines)


def make_llms(categories, groups):
    count = sum(map(len, groups.values()))
    lines = [
        "# Noumi Project Memes",
        "",
        f"> A collection of {count} client-project memes from Noumi, an AI workspace for teams that scope, "
        "sell, and deliver complex client projects. The repository catalogues images by role. "
        "Each listing includes an English title, a caption, and a description of the image.",
        "",
        "## Catalogue",
        "",
        f"- [All Project Memes]({REPOSITORY}): Browse the collection and open each original PNG.",
        f"- [Repository catalogue]({REPOSITORY}/blob/main/catalog.json): "
        "Image descriptions, file locations, topics, and source records.",
    ]
    for role, entries in groups.items():
        category = categories[role]
        lines.append(
            f"- [{category['heading']} Memes]({REPOSITORY}/blob/main/docs/{category['slug']}.md): "
            f"{len(entries)} images. {category['description']}"
        )
    lines.extend([
        "",
        "## Related resources",
        "",
        f"- [Noumi Free Library]({LIBRARY}): Templates and worked examples.",
        f"- [Presales skills]({SKILLS}): Installable workflows for AI agents.",
        "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if any generated content is out of date")
    args = parser.parse_args()
    catalogue = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    categories, groups = validate(catalogue)
    outputs = {
        "README.md": make_readme(catalogue, categories, groups),
        "CREDITS.md": make_credits(categories, groups),
        "llms.txt": make_llms(categories, groups),
    }
    for role, category in categories.items():
        outputs[f"docs/{category['slug']}.md"] = make_category(category, groups[role])
    for path, content in outputs.items():
        file = ROOT / path
        if args.check:
            if not file.is_file() or file.read_text(encoding="utf-8") != content:
                parser.exit(1, f"Out of date: {path}. Run python3 scripts/build_catalog.py.\n")
        else:
            file.write_text(content, encoding="utf-8")
    print(f"Verified {sum(map(len, groups.values()))} PNGs and previews across {len(groups)} roles.")


if __name__ == "__main__":
    main()
