"""Shared helpers for the readme-generator context scripts.

Both scan_local.py (Claude Code / local project root) and fetch_github.py
(GitHub URL) produce the SAME report shape so the SKILL.md workflow downstream
is identical regardless of where the project came from. Stdlib only — no pip
install required in the user's environment.
"""

import json

# Directories whose contents never belong in a documentation scan.
IGNORE_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv",
    "env", ".env", "dist", "build", ".next", ".nuxt", "target", "out",
    ".idea", ".vscode", "coverage", ".pytest_cache", ".mypy_cache",
    ".gradle", "vendor", ".terraform", ".cache", "bin", "obj", ".dart_tool",
}

# Files that signal a project type. First match wins, so order matters
# (more specific signals first).
PROJECT_TYPE_RULES = [
    ("pubspec.yaml", "Flutter / Dart app"),
    ("next.config.js", "Next.js web app"),
    ("next.config.mjs", "Next.js web app"),
    ("package.json", "Node.js / JavaScript project"),
    ("pyproject.toml", "Python project"),
    ("setup.py", "Python package"),
    ("requirements.txt", "Python project"),
    ("Cargo.toml", "Rust project"),
    ("go.mod", "Go project"),
    ("pom.xml", "Java (Maven) project"),
    ("build.gradle", "Java/Kotlin (Gradle) project"),
    ("Gemfile", "Ruby project"),
    ("composer.json", "PHP project"),
    ("Dockerfile", "Containerized service"),
]

# Manifest / config files worth reading in full (truncated) for context.
INTERESTING_FILES = [
    "package.json", "pyproject.toml", "setup.py", "setup.cfg",
    "requirements.txt", "Cargo.toml", "go.mod", "pom.xml", "build.gradle",
    "Gemfile", "composer.json", "pubspec.yaml", "Makefile", "Dockerfile",
    "docker-compose.yml", "docker-compose.yaml",
]

MAX_FILE_CHARS = 4000   # per-file truncation when echoing manifest contents
MAX_TREE_ENTRIES = 400  # cap the rendered tree so output stays readable


def basename(path):
    return path.replace("\\", "/").rstrip("/").split("/")[-1]


def detect_project_type(rel_paths):
    """Return a human label for the project type, from a list of relative paths."""
    names = {basename(p).lower() for p in rel_paths}
    # Also catch language-specific extensions for .NET / generic cases.
    has_csproj = any(p.lower().endswith(".csproj") for p in rel_paths)
    for signal, label in PROJECT_TYPE_RULES:
        if signal.lower() in names:
            return label
    if has_csproj:
        return ".NET project"
    return "Unknown / general project"


def find_paths(rel_paths, target_basenames_lower):
    """Return paths whose basename matches any in the set (case-insensitive)."""
    out = []
    for p in rel_paths:
        if basename(p).lower() in target_basenames_lower:
            out.append(p)
    return out


def find_readme(rel_paths):
    for p in rel_paths:
        b = basename(p).lower()
        if b == "readme.md" or b == "readme" or b.startswith("readme."):
            return p
    return None


def render_tree(rel_paths, max_entries=MAX_TREE_ENTRIES):
    """Render an indented directory tree from a flat list of relative paths."""
    tree = {}
    for p in sorted(set(rel_paths)):
        parts = [seg for seg in p.replace("\\", "/").split("/") if seg]
        node = tree
        for seg in parts:
            node = node.setdefault(seg, {})

    lines = []
    count = [0]
    truncated = [False]

    def walk(node, prefix):
        # directories (have children) first, then files, each alphabetical
        items = sorted(node.items(), key=lambda kv: (len(kv[1]) == 0, kv[0].lower()))
        for name, child in items:
            if count[0] >= max_entries:
                truncated[0] = True
                return
            is_dir = len(child) > 0
            lines.append(f"{prefix}{name}{'/' if is_dir else ''}")
            count[0] += 1
            if is_dir:
                walk(child, prefix + "  ")

    walk(tree, "")
    if truncated[0]:
        lines.append(f"... (tree truncated at {max_entries} entries)")
    return "\n".join(lines)


def _truncate(text):
    if text is None:
        return "(could not read)"
    if len(text) > MAX_FILE_CHARS:
        return text[:MAX_FILE_CHARS] + f"\n... (truncated, {len(text)} chars total)"
    return text


def _package_json_highlights(text):
    try:
        data = json.loads(text)
    except Exception:
        return ""
    bits = []
    for key in ("name", "version", "description"):
        if data.get(key):
            bits.append(f"- {key}: {data[key]}")
    if isinstance(data.get("scripts"), dict) and data["scripts"]:
        bits.append("- scripts: " + ", ".join(sorted(data["scripts"].keys())))
    deps = {}
    for dkey in ("dependencies", "devDependencies"):
        if isinstance(data.get(dkey), dict):
            deps.update(data[dkey])
    notable = [d for d in ("next", "react", "vue", "svelte", "express",
                           "@angular/core", "tailwindcss", "framer-motion")
               if d in deps]
    if notable:
        bits.append("- notable deps: " + ", ".join(notable))
    return "\n".join(bits)


def build_report(source_label, rel_paths, file_contents, extra_meta=None):
    """Assemble the markdown context report both scripts emit.

    source_label: e.g. "local path: /home/me/project" or "github: owner/repo@main"
    rel_paths:    list of repo-relative path strings (files; dirs optional)
    file_contents: dict of {rel_path: text} for files actually read
    extra_meta:   optional dict of source-specific facts (description, license, ...)
    """
    rel_paths = list(rel_paths)
    out = []
    out.append("# Project context report")
    out.append(f"\nSource: {source_label}")
    out.append(f"Detected project type: **{detect_project_type(rel_paths)}**")

    if extra_meta:
        out.append("\n## Source metadata")
        for k, v in extra_meta.items():
            if v:
                out.append(f"- {k}: {v}")

    # Signals
    out.append("\n## Signals")
    readme = find_readme(rel_paths)
    out.append(f"- Existing README: {readme if readme else 'NONE FOUND'}")
    license_files = find_paths(rel_paths, {"license", "license.md", "license.txt",
                                           "licence", "copying"})
    out.append(f"- License file: {', '.join(license_files) if license_files else 'NONE FOUND'}")
    ci = [p for p in rel_paths if "/.github/workflows/" in ("/" + p)]
    out.append(f"- CI workflows: {len(ci)} file(s)" if ci else "- CI workflows: none detected")
    dockerfiles = find_paths(rel_paths, {"dockerfile", "docker-compose.yml",
                                         "docker-compose.yaml"})
    out.append(f"- Containerization: {', '.join(dockerfiles) if dockerfiles else 'none detected'}")
    out.append(f"- Total files seen: {len(rel_paths)}")

    # Directory tree
    out.append("\n## Directory structure")
    out.append("```")
    out.append(render_tree(rel_paths))
    out.append("```")

    # Manifest / config contents
    out.append("\n## Key files")
    if not file_contents:
        out.append("(none read)")
    for path in sorted(file_contents.keys()):
        out.append(f"\n### {path}")
        if basename(path).lower() == "package.json":
            hi = _package_json_highlights(file_contents[path])
            if hi:
                out.append(hi)
        out.append("```")
        out.append(_truncate(file_contents[path]))
        out.append("```")

    # Existing README content (so the model can audit it)
    if readme and readme in file_contents:
        pass  # already echoed above
    elif readme:
        out.append(f"\n## Existing README content ({readme})")
        out.append("(was not fetched — read it directly before auditing)")

    out.append("\n---")
    out.append("Use this report to ground the README. Verify any command, path, "
               "or flag against the actual files above before documenting it. "
               "If a detail is not visible here, flag it for the user rather than "
               "inventing it.")
    return "\n".join(out)
