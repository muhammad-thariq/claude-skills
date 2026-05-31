#!/usr/bin/env python3
"""Scan a local project root and emit a context report for README generation.

This is the Claude Code / local mode: it reads the actual files on disk so the
README is grounded in the real project, not assumptions.

Usage:
    python scan_local.py [path]        # defaults to current directory

Example:
    python scan_local.py .
    python scan_local.py ~/code/my-app
"""

import argparse
import os
import sys

# scan_local.py lives next to report.py, so its directory is on sys.path[0].
import report as R


def collect(root):
    rel_paths = []
    file_contents = {}
    root = os.path.abspath(os.path.expanduser(root))

    for dirpath, dirnames, filenames in os.walk(root):
        # prune ignored directories in place so os.walk doesn't descend
        dirnames[:] = [d for d in dirnames if d not in R.IGNORE_DIRS
                       and not (d.startswith(".") and d not in (".github",))]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace("\\", "/")
            rel_paths.append(rel)

    # Read the files worth echoing: known manifests + any README at the root.
    interesting_lower = {f.lower() for f in R.INTERESTING_FILES}
    for rel in rel_paths:
        base = R.basename(rel).lower()
        is_manifest = base in interesting_lower
        is_root_readme = (base.startswith("readme") and "/" not in rel)
        if is_manifest or is_root_readme:
            full = os.path.join(root, rel)
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as fh:
                    file_contents[rel] = fh.read()
            except Exception as e:
                file_contents[rel] = f"(could not read: {e})"

    return root, rel_paths, file_contents


def main():
    ap = argparse.ArgumentParser(description="Scan a local project root for README context.")
    ap.add_argument("path", nargs="?", default=".", help="Project root (default: current dir)")
    args = ap.parse_args()

    if not os.path.isdir(os.path.expanduser(args.path)):
        print(f"Error: not a directory: {args.path}", file=sys.stderr)
        sys.exit(1)

    root, rel_paths, file_contents = collect(args.path)
    if not rel_paths:
        print(f"Error: no readable files found under {root}", file=sys.stderr)
        sys.exit(1)

    print(R.build_report(f"local path: {root}", rel_paths, file_contents))


if __name__ == "__main__":
    main()
