#!/usr/bin/env python3
"""Inspect a clean playbook checkout. Prints results only and never alters files."""

import argparse
from hashlib import sha256
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import sys

import playbook

ROOT = Path(__file__).resolve().parent
MANIFEST = "MANIFEST.sha256"
EXTENSIONS = {".md", ".json", ".py", ".html", ".css", ".js"}
SUSPICIOUS = {
    "address": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "external URL": r"(?i)\b(?:https?|ftp)://",
    "absolute home path": r"(?i)(?:/(?:home|users|workspace)/|[a-z]:\\users\\)",
    "private key": r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----",
    "credential format": r"\b(?:gh[pousr]_[A-Za-z0-9]{25,}|AKIA[A-Z0-9]{16}|sk-[A-Za-z0-9_-]{20,})\b",
    "credential assignment": r"""(?ix)\b(?:password|api_key|access_token|secret)\s*[:=]\s*["'][^"'\n]{6,}["']""",
    "opaque identifier": r"(?i)\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b|\b[0-9a-f]{32,}\b",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []

    def handle_starttag(self, tag, attrs):
        self.paths.extend(v for k, v in attrs if k in ("href", "src"))


def files():
    paths = []
    for directory, subdirs, names in os.walk(ROOT, followlinks=False):
        base = Path(directory)
        for folder in subdirs[:]:
            if folder == "__pycache__" or (base == ROOT and folder == ".git"):
                subdirs.remove(folder)
            else:
                require(not (base / folder).is_symlink(), "Unexpected linked directory")
        for name in names:
            path = base / name
            rel = path.relative_to(ROOT).as_posix()
            require(not path.is_symlink() and path.is_file(), "Expected regular files")
            if rel == MANIFEST:
                continue
            require(rel in {".gitignore", ".gitattributes"} or (path.suffix in EXTENSIONS and
                    re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_./-]*", rel) and "/." not in rel),
                    "Unexpected path or file type in the checkout")
            paths.append(rel)
    return sorted(paths)


def inspect(rel, paths):
    path = ROOT / rel
    body = path.read_text(encoding="utf-8")
    require("\0" not in body and body.endswith("\n"), "Invalid text file")
    scan = body
    if rel == "maintenance/manifest.example.json":
        scan = re.sub(r'("sha256": ")(?:a{64}|b{64})"', r'\1fictional"', body)
    for label, pattern in SUSPICIOUS.items():
        require(not re.search(pattern, scan), "Review possible " + label + " in " + rel)
    targets = []
    if path.suffix == ".json":
        playbook.decode(body)
    if path.suffix == ".html":
        parser = Assets()
        parser.feed(body)
        parser.close()
        targets = parser.paths
    if path.suffix == ".md":
        targets = re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", body)
        require(body.count("```") % 2 == 0, "Unclosed fence in " + rel)
        for fence in re.findall(r"^```json\n(.*?)\n```$", body, re.M | re.S):
            playbook.decode(fence)
        tokens = re.findall(r"[\{]{2}[^{}]*[\}]{2}", body)
        allowed = set()
        if rel.startswith("prompts/") and path.stem != "README":
            allowed = {playbook.PLACEHOLDER}
        if rel.startswith("agents/") and path.stem != "README":
            allowed = {playbook.BRIEF}
        require(set(tokens) == allowed, "Unexpected template field in " + rel)
        if path.name == "SKILL.md":
            header = re.match(r"^---\nname: ([a-z0-9-]+)\ndescription: ([^\n]+)\n---\n", body)
            require(header and header[1] == path.parent.name and len(header[1]) <= 64 and
                    len(header[2]) <= 1024, "Skill header mismatch in " + rel)
    for dest in targets:
        require(dest and not dest.startswith("/") and ":" not in dest, "Nonlocal link in " + rel)
        linked = (path.parent / dest).resolve()
        require(linked.is_relative_to(ROOT) and linked.relative_to(ROOT).as_posix() in paths,
                "Unresolved link in " + rel)
    return len(targets)


def validate_catalog(paths):
    records = playbook.catalog()
    slugs = {Path(p).stem for p in paths if p.startswith("prompts/") and not p.endswith("README.md")}
    require(slugs == set(records), "Card inventory differs from catalog")
    schedule = (ROOT / "scheduled-tasks/README.md").read_text(encoding="utf-8")
    for slug, row in records.items():
        doc = (ROOT / "prompts" / (slug + ".md")).read_text(encoding="utf-8")
        require(doc.startswith("# " + row["title"] + "\n") and "UTC" in row["trigger"] and
                row["trigger"] in doc and row["trigger"] in schedule and
                "../prompts/" + slug + ".md" in schedule and row["origin"] in doc,
                "Exercise metadata differs for " + slug)
        playbook.schedule_preview.preview(row["example_schedule"])
        template, sample, expected = playbook.card(slug)
        require(playbook.rules.evaluate(slug, sample) == expected, "Bad sample " + slug)
        require("{{" not in template.replace(playbook.PLACEHOLDER, playbook.formatted(sample)),
                "Unfilled prompt in " + slug)
    for name in playbook.roles():
        require("{{" not in playbook.agent_prompt(name), "Unfilled brief in " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--propose", action="store_true", help="print proposed checksums for private review")
    args = parser.parse_args()
    names = files()
    links = sum(inspect(name, names) for name in names)
    validate_catalog(names)
    expected = "".join(sha256((ROOT / rel).read_bytes()).hexdigest() + "  " + rel + "\n" for rel in names)
    if args.propose:
        sys.stdout.write(expected)
    else:
        require((ROOT / MANIFEST).read_bytes() == expected.encode("utf-8"), "Snapshot differs from manifest")
        print("Verified {} files plus the manifest and {} local links.".format(len(names), links))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, TypeError, RecursionError) as exc:
        print("Verification failed:", str(exc) if type(exc) is ValueError else type(exc).__name__, file=sys.stderr)
        sys.exit(1)
