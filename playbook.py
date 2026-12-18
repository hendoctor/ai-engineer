#!/usr/bin/env python3
"""Run the playbook's offline exercises. Uses only the Python standard library."""

import argparse
import json
from pathlib import Path
import re
import sys

import rules
import schedule_preview

ROOT = Path(__file__).resolve().parent
MAX_INPUT = 65536
PLACEHOLDER = "{{INPUT_JSON}}"


def reject_duplicates(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("Duplicate JSON field")
        result[name] = value
    return result


def decode(content):
    def bad_number(_):
        raise ValueError("Invalid JSON number")

    return json.loads(content, object_pairs_hook=reject_duplicates, parse_constant=bad_number)


def catalog():
    rows = decode((ROOT / "catalog.json").read_text(encoding="utf-8"))
    fields = {"id", "title", "category", "origin", "trigger", "agent", "skill", "example_schedule"}
    badges = {"Configured", "Recorded", "Practice", "Paused", "Finished"}
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a list of exercises")
    for row in rows:
        if not isinstance(row, dict) or set(row) != fields or row["origin"] not in badges:
            raise ValueError("Unexpected catalog fields")
        for key in ("id", "agent", "skill"):
            if not isinstance(row[key], str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,63}", row[key]):
                raise ValueError("Invalid name in catalog")
    slugs = [row["id"] for row in rows]
    if len(set(slugs)) != len(rows) or set(slugs) != set(rules.HANDLERS):
        raise ValueError("Catalog and handlers disagree")
    return {row["id"]: row for row in rows}


def exercise(path, token):
    doc = path.read_text(encoding="utf-8")
    fences = re.findall(r"^```(text|json)\n(.*?)\n```$", doc, re.M | re.S)
    if [lang for lang, _ in fences] != ["text", "json", "json"]:
        raise ValueError("Bad card structure")
    template, sample, expected = [body for _, body in fences]
    if template.count(token) != 1:
        raise ValueError("Bad placeholder count")
    return template, decode(sample), decode(expected)


BRIEF = "{{BRIEF_JSON}}"


def card(slug):
    if slug not in rules.HANDLERS:
        raise ValueError("Unknown exercise")
    return exercise(ROOT / "prompts" / (slug + ".md"), PLACEHOLDER)


def roles():
    return sorted({row["agent"] for row in catalog().values()})


def agent_prompt(role):
    if role not in roles():
        raise ValueError("Unknown reviewer")
    prompt, brief, answer = exercise(ROOT / "agents" / (role + ".md"), BRIEF)
    if not all(isinstance(item, dict) and item for item in (brief, answer)):
        raise ValueError("Bad reviewer example")
    return prompt.replace(BRIEF, formatted(brief))


def formatted(data):
    return json.dumps(data, indent=2, ensure_ascii=True, allow_nan=False)


def check():
    entries = catalog()
    failed = []
    for slug, item in entries.items():
        template, sample, expected = card(slug)
        prompt = template.replace(PLACEHOLDER, formatted(sample))
        outcome = rules.evaluate(slug, sample)
        if "{{" in prompt or formatted(decode(prompt.split("Input JSON follows.\n")[-1])) != formatted(sample):
            failed.append((slug, "prompt mismatch"))
        if outcome != expected:
            failed.append((slug, "decision mismatch"))
        for rel in ("skills/{}/SKILL.md".format(item["skill"]), "agents/{}.md".format(item["agent"])):
            if not (ROOT / rel).is_file():
                failed.append((slug, "missing companion " + rel))
    for role in roles():
        if "{{" in agent_prompt(role):
            failed.append((role, "unfilled brief"))
    for slug, error in failed:
        print(slug, error, file=sys.stderr)
    if not failed:
        print("Verified {} simulated decisions and rendered prompts.".format(len(entries)))
    return int(bool(failed))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = parser.add_subparsers(dest="command", required=True)
    tasks.add_parser("list", help="print the exercises")
    tasks.add_parser("check", help="check every published example against the reference rules")
    schedule = tasks.add_parser("schedule", help="preview seven fictional UTC days or describe an event")
    schedule.add_argument("slug", choices=sorted(rules.HANDLERS), metavar="EXERCISE")
    schedule.add_argument("--start", default=schedule_preview.DEFAULT_START, help="example first day, YYYY-MM-DD")
    role = tasks.add_parser("agent", help="render a reviewer prompt with its simulated brief")
    role.add_argument("role", choices=roles())
    for action, help_text in (
        ("prompt", "render the complete prompt"),
        ("run", "compute the reference decision"),
        ("sample", "print a simulated input"),
    ):
        sub = tasks.add_parser(action, help=help_text)
        sub.add_argument("slug", choices=sorted(rules.HANDLERS), metavar="EXERCISE")
        if action != "sample":
            sub.add_argument("--stdin", action="store_true", help="read a synthetic JSON object from stdin")
    args = parser.parse_args(argv)
    if args.command == "list":
        for row in catalog().values():
            print("{id:<20} {origin:<12} {title}".format(**row))
        return 0
    if args.command == "check":
        return check()

    if args.command == "schedule":
        try:
            planned = schedule_preview.preview(catalog()[args.slug]["example_schedule"], args.start)
        except (ValueError, KeyError):
            parser.error("invalid example schedule or start date")
        print(formatted(planned))
        return 0
    if args.command == "agent":
        print(agent_prompt(args.role))
        return 0
    template, sample, _ = card(args.slug)
    if args.command == "sample":
        print(formatted(sample))
        return 0
    try:
        if args.stdin:
            raw = sys.stdin.buffer.read(MAX_INPUT + 1)
            if len(raw) > MAX_INPUT:
                raise ValueError("Input too large")
            sample = decode(raw.decode("utf-8"))
        result = rules.evaluate(args.slug, sample)
    except (ValueError, RecursionError):
        result = rules.invalid()
    if result == rules.invalid():
        print(formatted(result))
        return 2
    if args.command == "prompt":
        print(template.replace(PLACEHOLDER, formatted(sample)))
    else:
        print(formatted(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
