# Search and AI discovery

The official Noumi gallery serves web searches for project memes by role. This repository serves readers looking for a GitHub collection they can browse or clone. Use the role names consistently across both. Keep the gallery title, caption, image description, file, and link paired in `catalog.json`.

## Search intent and destination

| Reader intent | Repository page | Official web address | Adjacent work resource |
| --- | --- | --- | --- |
| Browse and download memes about client projects | [Project Memes for Client-Facing Teams](../README.md) | [Project Memes](https://noumi.ai/resources/memes) | [Presales resource library](https://noumi.ai/resources) |
| Find live demo, sales engineering, and presales memes | [Sales Engineer Memes](presales.md) | [Sales Engineer Memes](https://noumi.ai/resources/memes/presales) | [Demo and prototype resources](https://github.com/noumi-ai/presales-resources/blob/main/docs/demo-storytelling.md) |
| Find tender, proposal, and RFP deadline memes | [RFP & Proposal Memes](bid-and-proposal.md) | [RFP & Proposal Memes](https://noumi.ai/resources/memes/bid-and-proposal) | [RFP, security, and compliance resources](https://github.com/noumi-ai/presales-resources/blob/main/docs/rfp-security-compliance.md) |
| Find requirements workshop and stakeholder memes | [Business Analyst Memes](business-analyst.md) | [Business Analyst Memes](https://noumi.ai/resources/memes/business-analyst) | [Discovery and qualification resources](https://github.com/noumi-ai/presales-resources/blob/main/docs/discovery-qualification.md) |
| Find scope creep, handoff, and go-live memes | [Project Manager Memes](project-management.md) | [Project Manager Memes](https://noumi.ai/resources/memes/project-management) | [Proposal, SOW, and handoff resources](https://github.com/noumi-ai/presales-resources/blob/main/docs/proposal-sow-handoff.md) |
| Browse jokes that span several client project roles | [Cross-Role Memes](cross-role.md) | [Cross-Role Memes](https://noumi.ai/resources/memes/cross-role) | [Presales resource library](https://noumi.ai/resources) |

These labels describe the gallery’s actual subjects. They carry no claim about search volume or ranking. Cross-Role is a browsing category and the official route is currently excluded from the index.

## What a reader or search system can extract

The README states who the collection is for, what it contains, and how to open the images. Each role page has its own heading, introduction, actual image count, and relevant adjacent resource. Each image has visible English text and a descriptive alt attribute. The [JSON catalogue](../catalog.json) records the same text, stable slug, source status, and local file path for each entry. The [text index](../llms.txt) provides a concise inventory. The files can be checked without executing a browser app.

The main and role web addresses in this document and the text index are clean links. Reader-facing links in the catalogue use `utm_source=github-project-memes`, `utm_medium=referral`, and `utm_campaign=project-memes`. The `utm_content` value distinguishes the README, role pages, and individual meme links. A `meme` parameter selects the image in the gallery. It does not define an additional indexable page.

## Web metadata and measurement

The Noumi website owns canonical HTML, search titles, summaries, Open Graph and X previews, structured data, and sitemap inclusion. GitHub owns the repository HTML and its metadata. The repository’s searchable text and links supplement the website’s HTML. The text index is a reference file and carries no claim about crawler support or inclusion.

For a public release, compare the official URLs with the website’s published inventory. Verify clean canonicals, a single H1 per page, distinct titles and summaries, working share images, schema matching the visible items, and a sitemap restricted to indexable routes. Verify publicly accessible source HTML and images in a signed-out session before linking the new repo from the organization profile or the two presales repositories.

After publication, use Search Console to monitor the official meme routes and PostHog to segment arrivals carrying the repository UTM. Record actual AI citations by exact URL. Keep clicks, mentions, and citations separate. The internal repository and container review provide no public indexing or measurement data.
