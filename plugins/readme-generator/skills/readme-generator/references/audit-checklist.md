# README Audit Checklist

When improving an existing README, run through this before rewriting. Catch the *bugs* first (things that are wrong), then assess *completeness* (things that are missing), then *quality* (things that could be sharper). Report them in that order so the user sees the urgent stuff up top.

## Bugs — things that are actually wrong

These mislead readers or break on copy-paste. They matter most because the author usually can't see them in their own work.

- **Dead internal anchors.** Every TOC entry and "Back to Top" link must point to a heading that exists. The slug is the heading text lowercased, spaces → hyphens, punctuation/emoji stripped. A link to `#old-title` when the heading is now "New Title" is dead.
- **Name inconsistency.** The H1 title, the `git clone` URL, and the project-structure root folder should all agree. A clone command pointing at a renamed/old repo sends people to a 404 or the wrong directory.
- **Number / sequence drift.** If the same ordered steps appear in two places (e.g. an architecture pipeline and a CLI walkthrough), their numbers and contents must match. They drift apart over edits. Fix by making one canonical numbered list and pointing the other at it.
- **Commands that won't run as written.** Wrong file names, paths that don't exist, missing prerequisite steps, flags the script doesn't accept. Verify against the real source where possible; flag for confirmation where not.
- **Stale versions / counts.** Badges or prose claiming versions, counts, or status that no longer match the code (`requirements.txt`, package manifest, etc.).
- **Broken external links / images.** Links to moved pages or images that 404.
- **Copy-paste hazards.** Multi-line code blocks that silently assume a working directory, an activated environment, or a prior step.

## Completeness — things that are missing

Check whether each of these *should* exist for this project type (see `template.md`) and is absent:

- License section and a real `LICENSE` file (the most common serious gap on public repos).
- Prerequisites with concrete versions and hardware needs.
- A configuration section, when behavior is tunable but undocumented.
- Troubleshooting, when the setup is finicky.
- A demo visual, when the project has visual output but shows none.
- Third-party model/dataset license credits, when such assets are bundled.
- Table of Contents, when the doc is long enough to scroll.

## Quality — things that could be sharper

- **Lede is weak.** No one-line "what + for whom" near the top; reader has to dig to learn what the thing is.
- **Feature list is a noun dump** rather than benefit-oriented.
- **Walls of prose** where a table (endpoints, env vars, events, troubleshooting) would be far more scannable — or the reverse, tables used for what should be flowing explanation.
- **Inconsistent formatting** — mixed heading styles, code that isn't in fenced blocks, ad-hoc emphasis.
- **Over-documentation** — long sections that don't pull their weight and bury the parts people need.
- **Voice flattened** — if you're revising, you've replaced the author's character with generic boilerplate. Keep their style; fix the substance.

## The honesty rule

Anything you document by inference rather than from seeing the real source (exact CLI flags, a license choice, whether a path exists) must be surfaced to the user as "confirm this against your code" rather than presented as verified fact. A confidently wrong README is worse than an incomplete one.
