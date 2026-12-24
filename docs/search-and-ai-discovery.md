# Search and AI discovery

This GitHub repository is the public home for browsing and downloading the Project Memes collection. Its pages link to related templates and skills on Noumi. The planned website gallery will serve its own search landing pages when published.

## Search intent and destination

| Reader intent | Repository page | Live resource on Noumi | Planned gallery path |
| --- | --- | --- | --- |
| Browse and download memes about client projects | [Project Memes for Client-Facing Teams](../README.md) | [Presales resource library](https://noumi.ai/resources) | `/resources/memes` |
| Find live demo, sales engineering, and presales memes | [Sales Engineer Memes](presales.md) | [Demo and prototype resources](https://noumi.ai/resources/demo-storytelling) | `/resources/memes/presales` |
| Find tender, proposal, and RFP deadline memes | [RFP & Proposal Memes](bid-and-proposal.md) | [RFP, security, and compliance resources](https://noumi.ai/resources/rfp-security-compliance) | `/resources/memes/bid-and-proposal` |
| Find requirements workshop and stakeholder memes | [Business Analyst Memes](business-analyst.md) | [Discovery and qualification resources](https://noumi.ai/resources/discovery-qualification) | `/resources/memes/business-analyst` |
| Find scope creep, handoff, and go-live memes | [Project Manager Memes](project-management.md) | [Proposal, SOW, and handoff resources](https://noumi.ai/resources/proposal-sow-handoff) | `/resources/memes/project-management` |
| Browse jokes that span several client project roles | [Cross-Role Memes](cross-role.md) | [Presales resource library](https://noumi.ai/resources) | `/resources/memes/cross-role` |

These labels describe the collection’s subjects. Cross-Role is a browsing category and its planned gallery route is excluded from the website sitemap.

## What a reader or search system can extract

The README states who the collection is for, what it contains, and how to open the images. Each role page has its own heading, introduction, image count, and related work resource. Each image has a visible title and caption, a descriptive alt attribute, and a stable repository path. The [JSON catalogue](../catalog.json) records the same text, slug, source status, and local file path for each entry. The [text index](../llms.txt) provides an inventory.

## Traffic to Noumi

The repository’s About link and the README link beneath the first two memes open Noumi’s public Free Library. The role pages lead to relevant, live destinations by topic. Reader-facing links use `utm_source=github-project-memes`, `utm_medium=referral`, and `utm_campaign=project-memes`. The `utm_content` value identifies the About link, README placement, or role page. In PostHog, use this source and campaign to segment arrivals. Keep arrival, signup, and first product use distinct.

## Website metadata and measurement

GitHub builds the repository’s HTML from Markdown and generates document titles. The repository can set its About description, topics, homepage link, and one repository-wide social preview. Category pages have independent URLs and H1s. Their HTML metadata comes from GitHub.

The website gallery controls its search titles, descriptions, canonical URLs, Open Graph and X previews, JSON-LD, and sitemap entries. These checks belong to the website release. The text index describes the repository and its public files.

Before publishing the website gallery, verify clean canonicals, distinct titles and summaries, working share images, schema matching the visible items, and a sitemap restricted to live indexable routes. After publication, use Search Console to monitor the website meme URLs and record AI citations by the exact cited URL. Track mentions separately from citations.
