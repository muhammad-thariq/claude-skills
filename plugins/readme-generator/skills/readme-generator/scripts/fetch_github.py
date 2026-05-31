#!/usr/bin/env python3
"""Fetch a GitHub repository's structure and key files for README generation.

This is the link mode: given a GitHub URL it uses the GitHub REST API (which is
reachable even when the HTML site blocks scraping) to enumerate the file tree
and pull manifests + the existing README. Stdlib only.

Usage:
    python fetch_github.py <github-url-or-owner/repo> [--branch BRANCH]

Examples:
    python fetch_github.py https://github.com/torvalds/linux
    python fetch_github.py muhammad-thariq/video-analysis-automation
    python fetch_github.py https://github.com/owner/repo/tree/dev

Auth: set the GITHUB_TOKEN environment variable to raise the unauthenticated
rate limit (60/hr) to 5000/hr and to read private repos you have access to.
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

import report as R

API = "https://api.github.com"
RAW = "https://raw.githubusercontent.com"


def parse_target(s):
    """Return (owner, repo, branch_or_None) from a URL or owner/repo shorthand."""
    s = s.strip()
    branch = None
    m = re.search(r"github\.com[:/]+([^/]+)/([^/#?]+?)(?:\.git)?(?:/(?:tree|blob)/([^/#?]+))?(?:[/#?].*)?$", s)
    if m:
        owner, repo, branch = m.group(1), m.group(2), m.group(3)
        return owner, repo, branch
    # shorthand: owner/repo
    m = re.match(r"^([^/\s]+)/([^/\s]+?)(?:\.git)?$", s)
    if m:
        return m.group(1), m.group(2), None
    raise ValueError(f"Could not parse a GitHub owner/repo from: {s!r}")


def _request(url, accept="application/vnd.github+json"):
    req = urllib.request.Request(url)
    req.add_header("Accept", accept)
    req.add_header("User-Agent", "readme-generator-skill")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def get_repo_meta(owner, repo):
    data = json.loads(_request(f"{API}/repos/{owner}/{repo}"))
    lic = (data.get("license") or {}).get("spdx_id") or (data.get("license") or {}).get("name")
    return {
        "default_branch": data.get("default_branch", "main"),
        "meta": {
            "description": data.get("description"),
            "license (GitHub-detected)": lic,
            "primary language": data.get("language"),
            "stars": data.get("stargazers_count"),
            "homepage": data.get("homepage"),
            "is private": data.get("private"),
        },
    }


def get_tree(owner, repo, branch):
    url = f"{API}/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
    data = json.loads(_request(url))
    paths = []
    for node in data.get("tree", []):
        if node.get("type") == "blob":
            p = node["path"]
            parts = p.split("/")
            # skip ignored dirs anywhere in the path
            if any(seg in R.IGNORE_DIRS for seg in parts[:-1]):
                continue
            paths.append(p)
    return paths, data.get("truncated", False)


def fetch_raw(owner, repo, branch, path):
    url = f"{RAW}/{owner}/{repo}/{branch}/{path}"
    try:
        return _request(url, accept="text/plain")
    except Exception as e:
        return f"(could not fetch: {e})"


def main():
    ap = argparse.ArgumentParser(description="Fetch a GitHub repo for README context.")
    ap.add_argument("target", help="GitHub URL or owner/repo")
    ap.add_argument("--branch", default=None, help="Branch (defaults to repo default)")
    args = ap.parse_args()

    try:
        owner, repo, url_branch = parse_target(args.target)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        meta = get_repo_meta(owner, repo)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f"Error: repo {owner}/{repo} not found (or private without a token).",
                  file=sys.stderr)
        elif e.code == 403:
            print("Error: GitHub API rate limit hit. Set GITHUB_TOKEN to raise it.",
                  file=sys.stderr)
        else:
            print(f"Error: GitHub API returned HTTP {e.code}.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error contacting GitHub API: {e}", file=sys.stderr)
        sys.exit(1)

    branch = args.branch or url_branch or meta["default_branch"]

    try:
        rel_paths, truncated = get_tree(owner, repo, branch)
    except Exception as e:
        print(f"Error fetching file tree for branch {branch!r}: {e}", file=sys.stderr)
        sys.exit(1)

    if truncated:
        meta["meta"]["note"] = "file tree was truncated by the GitHub API (very large repo)"

    # Decide which files to pull: known manifests + the README, by basename.
    interesting_lower = {f.lower() for f in R.INTERESTING_FILES}
    to_fetch = []
    for p in rel_paths:
        base = R.basename(p).lower()
        if base in interesting_lower or base.startswith("readme"):
            to_fetch.append(p)
    # keep it bounded
    to_fetch = to_fetch[:25]

    file_contents = {}
    for p in to_fetch:
        file_contents[p] = fetch_raw(owner, repo, branch, p)

    label = f"github: {owner}/{repo}@{branch}"
    print(R.build_report(label, rel_paths, file_contents, extra_meta=meta["meta"]))


if __name__ == "__main__":
    main()
