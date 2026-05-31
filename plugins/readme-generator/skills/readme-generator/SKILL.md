---
name: readme-generator
description: Generate, audit, or improve best-practice README files for software projects. Use this whenever the user wants to create, write, review, critique, or improve a README (or README.md), asks whether their project documentation "follows best practices" or is "good enough," pastes a GitHub/GitLab repo link or project structure and wants documentation, or needs to document a codebase, library, CLI tool, API, or web app. Works from either a GitHub URL (fetched via the bundled script) or the current project root on disk (in Claude Code). Trigger even when the user just shares an existing README and says "is this good?", "make this better," or "revise mine" — and even when they don't say the word "README" but clearly want project documentation for others to read.
---

# README Generator

This skill produces README files that meet the bar a senior engineer or hiring reviewer expects: clear, navigable, accurate, and complete enough that a stranger can install and run the project without asking questions. It works in two modes that share the same standards:

- **Audit + revise** — the user already has a README and wants to know if it's good and/or have it improved.
- **Generate from scratch** — the user has a project (repo, code, description) but little or no README.

The goal is not to impose a rigid template on every project. It is to apply a consistent set of principles while respecting the project's nature and the author's voice. A CLI tool, a research library, and a SaaS web app need different READMEs; the judgment about *which* sections matter is part of the work.

## Workflow

### 1. Gather real context — never document from assumptions

A README is only as good as its accuracy. Before writing anything, ground yourself in what the project actually is. There are two bundled scripts that produce an identical **context report** (project type, signals, directory tree, manifest contents, existing README) — use whichever matches the input. Both are stdlib-only Python, no install needed.

**Mode A — GitHub link.** When the user gives a repo URL (or `owner/repo`), run:
```bash
python scripts/fetch_github.py <github-url-or-owner/repo>
```
This uses the GitHub REST API, which works even though the GitHub HTML site blocks scraping — so do not try to `web_fetch` the repo page and give up when it's blocked; use this script instead. It pulls the file tree, manifests, and the existing README. If it reports a rate limit, tell the user they can set `GITHUB_TOKEN` to raise it; if 404, the repo may be private or misspelled.

**Mode B — local project root (Claude Code).** When you're running with filesystem access to the actual project (the common Claude Code case), read the real files rather than asking the user to paste them:
```bash
python scripts/scan_local.py <path>   # defaults to current directory
```
This walks the project (pruning `node_modules`, `.git`, build dirs, etc.), detects type, and reads manifests + the root README.

**Either way:** treat the report as source of truth over your own guesses, and use the directory tree to verify that any file, script, or command you document actually exists. If the user simply **pasted a README or code** inline with no link or path, read that directly — no script needed.

From the report, identify the **project type** (CLI, library/package, web app, API/service, ML pipeline, mobile app, infra/config) and infer the **primary audience** (end users, contributors, recruiters/portfolio viewers, internal team). These two facts drive every later decision about which sections to include.

If a crucial detail is genuinely unknowable (e.g. the exact CLI flags a script accepts, or which license the author wants), do **not** fabricate it. Flag it for the user to confirm — see step 4.

### 2. Audit against the standard (skip if generating from scratch)

When revising an existing README, do a deliberate audit pass before rewriting. Read `references/audit-checklist.md` for the full defect catalog. The highest-value things to catch are the ones authors rarely notice in their own work:

- **Broken internal links / "Back to Top" anchors** that point to a heading slug that no longer exists.
- **Name inconsistencies** — the clone URL, the title, and the folder name disagreeing with each other.
- **Step/number drift** — a numbered pipeline or list whose numbers don't match a second place the same steps are listed (e.g. CLI section vs. architecture section).
- **Missing license** — the single most common serious omission in public repos.
- **Commands that won't work as written** — wrong paths, missing prerequisites, copy-paste hazards.

Separate genuine *bugs* (things that are wrong and will mislead or break) from *enhancements* (things that would make it better). Lead with the bugs.

### 3. Draft or revise — follow the structure, keep the author's voice

Read `references/template.md` for the annotated section-by-section structure and guidance on which sections are essential vs. project-type-dependent.

Key principles while writing:

- **Front-load value.** Title, a one-line description of what the project does and for whom, a demo (GIF/screenshot/video) if one exists, then badges. A reader should understand the project in ten seconds.
- **Preserve the author's voice and existing strengths.** If they use emoji section headers, badges, and tables and it works, keep that style — don't sterilize it into corporate boilerplate. You are improving their README, not replacing it with yours.
- **Make it navigable.** Add a Table of Contents once the document is long enough to scroll (roughly 5+ major sections). Ensure every TOC link resolves to a real heading slug (lowercase, spaces → hyphens, punctuation/emoji dropped).
- **Single source of truth.** If the same information appears twice (e.g. pipeline steps in an overview and again in a CLI section), make them reference one canonical version so they can't drift apart again. A single numbered table that other sections point to is better than the same list typed three times.
- **Write runnable setup.** Prerequisites, install, configuration, and run steps should be copy-pasteable and complete. State version floors and hardware requirements concretely ("~8 GB VRAM" beats "a good GPU").
- **Tone matches the rest of the file**, not a report. Prose where prose reads better; tables for structured reference (endpoints, env vars, events); fenced code blocks for commands.

### 4. Flag the decisions only a human can make

End the response with a short, honest list of anything you couldn't verify or that requires the author's choice. Typical items:

- License — recommend a sensible default (MIT for most permissive/portfolio use) but make the user actually pick and add a `LICENSE` file; never invent that one exists.
- Any command, flag, or path you documented from inference rather than from seeing the real source — tell them to double-check it against the code before committing.
- Placeholder content (TODO badges, example values) that needs real values.

This honesty is the difference between a README that looks finished and one that is finished.

## Output

Produce the README as an actual `README.md` file (a real file the user can drop into their repo), not just inline text — it's a deliverable they will commit. Use the `create_file`/file tools and present it. Keep a brief inline summary of what changed and why, plus the step-4 flags. Don't bury the file under a long essay; the user wants the file and a short rationale.

## Reference files

- `scripts/fetch_github.py` — fetch a repo's tree + key files from a GitHub URL via the API (Mode A). Stdlib only.
- `scripts/scan_local.py` — scan a local project root on disk and emit the same report (Mode B). Stdlib only.
- `scripts/report.py` — shared helper both scripts use; not run directly.
- `references/template.md` — annotated best-practice README structure; which sections are essential vs. optional by project type.
- `references/audit-checklist.md` — full catalog of common README defects to check for when auditing, and the section-quality bar.
