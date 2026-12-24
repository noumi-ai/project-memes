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
GALLERY = "https://noumi.ai/resources/memes"
RESOURCES = "https://github.com/noumi-ai/presales-resources"
SKILLS = "https://github.com/noumi-ai/presales-skills"
FEATURED = ("small-custom-migration", "scoring-bid-shift", "workshop-empty-chair")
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


def gallery_url(path="", slug="", placement=""):
    url = f"{GALLERY}/{path}" if path else GALLERY
    query = {"meme": slug} if slug else {}
    if placement:
        query.update(
            utm_source="github-project-memes",
            utm_medium="referral",
            utm_campaign="project-memes",
            utm_content=placement,
        )
    return f"{url}?{urlencode(query)}" if query else url


def preview(entry, prefix):
    return f"[![{markdown(entry['alt'])}]({prefix}{entry['preview']})]({prefix}{entry['image']})"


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
        "# Project Memes for Client-Facing Teams",
        "",
        f"Noumi’s collection of {len(entries)} workplace memes covers what happens between the first demo and go-live. "
        "Find a familiar moment from sales engineering, bids and proposals, business analysis, or project delivery. "
        "Choose a role below, then select an image to open the full-size PNG.",
        "",
        "## Find memes by role",
        "",
        "| Collection | What you’ll find | Images |",
        "| --- | --- | ---: |",
    ]
    for role, category in categories.items():
        lines.append(
            f"| [{markdown(category['heading'])} Memes](docs/{category['slug']}.md) | "
            f"{markdown(category['description'])} | {len(groups[role])} |"
        )
    lines.extend([
        "",
        "## A few from the collection",
        "",
        "| A “tiny” migration | The wrong answer gets all the attention | A missing stakeholder |",
        "| --- | --- | --- |",
        "| " + " | ".join(preview(entries[slug], "") for slug in FEATURED) + " |",
        "| " + " | ".join(markdown(entries[slug]["hook"]) for slug in FEATURED) + " |",
        "",
        "## More from Noumi",
        "",
        "Noumi is LangCore’s AI workspace for teams that scope, sell, and deliver complex client projects.",
        "",
        f"- [Noumi Project Memes web gallery]({gallery_url(placement='readme')})",
        f"- [Free presales templates and resources]({RESOURCES})",
        f"- [Installable presales AI agent skills]({SKILLS})",
        "",
        "[Image credits and permissions](CREDITS.md) · [Machine-readable catalogue](catalog.json)",
        "",
    ])
    return "\n".join(lines)


def make_category(category, entries):
    role = category["key"]
    slug = category["slug"]
    resource_label, resource_path = RELATED[role]
    resource_url = f"{RESOURCES}/blob/main/docs/{resource_path}.md" if resource_path else RESOURCES
    heading = f"{category['heading']} Memes"
    lines = [
        f"# {heading}",
        "",
        f"{category['description']} This collection has {len(entries)} images. Select a preview to open the original PNG.",
        "",
        f"[All Project Memes](../README.md#find-memes-by-role) · "
        f"[{heading} on Noumi]({gallery_url(slug, placement='role-' + slug)})",
        "",
        "| Preview | Scenario | Image |",
        "| --- | --- | --- |",
    ]
    for entry in entries:
        tags = ", ".join(entry["tags"])
        lines.append(
            f"| {preview(entry, '../')} | **{markdown(entry['title'])}**<br>"
            f"{markdown(entry['hook'])}<br>Topics: {markdown(tags)} | "
            f"[PNG](../{entry['image']}) · "
            f"[On Noumi]({gallery_url(slug, entry['slug'], 'meme-' + slug)}) |"
        )
    lines.extend(["", f"For the work itself, see [{resource_label}]({resource_url}).", ""])
    return "\n".join(lines)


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
        f"- [All Project Memes]({GALLERY}): Official web gallery.",
        "- [Repository catalogue](https://github.com/noumi-ai/project-memes/blob/main/catalog.json): "
        "Image descriptions, file locations, topics, and source records.",
    ]
    for role, entries in groups.items():
        category = categories[role]
        lines.append(
            f"- [{category['heading']} Memes]({gallery_url(category['slug'])}): "
            f"{len(entries)} images. {category['description']}"
        )
    lines.extend([
        "",
        "## Related resources",
        "",
        f"- [Presales resources]({RESOURCES}): Templates and worked examples.",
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
