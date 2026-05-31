# claude-skills

A personal marketplace of [Claude Code](https://code.claude.com) skills.

## Skills

| Plugin | Description |
| :--- | :--- |
| `readme-generator` | Generate, audit, and improve best-practice README files from a GitHub URL or the current project root. |

## Install

In Claude Code:

```shell
/plugin marketplace add muhammad-thariq/claude-skills
/plugin install readme-generator@claude-skills
```

Or from your terminal:

```bash
claude plugin marketplace add muhammad-thariq/claude-skills
claude plugin install readme-generator@claude-skills
```

Then ask Claude to document a project — e.g. "audit and improve the README for this repo," or paste a GitHub link.

## Adding more skills

1. Create `plugins/<new-skill>/.claude-plugin/plugin.json` and `plugins/<new-skill>/skills/<new-skill>/SKILL.md`.
2. Add an entry to the `plugins` array in `.claude-plugin/marketplace.json`.
3. Bump the skill's `version` (in both manifests) and push.

## License

MIT
