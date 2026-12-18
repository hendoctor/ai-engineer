#!/usr/bin/env python3
"""Classify a proposed public-content diff without writing files or contacting a service."""

import argparse
import json
from pathlib import Path
import re
import sys

GATES = ("coverage_complete", "destination_verified", "baseline_matches", "previous_result_known")
FLAGS = ("implemented", "material", "rights_clear", "checks_pass", "boundary_changed")


def require(condition):
    if not condition:
        raise ValueError("Invalid manifest")


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def decode(raw):
    require(len(raw) <= 512 * 1024)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)


def index(items, proposed):
    require(type(items) is list and len(items) <= 1000)
    result = {}
    for item in items:
        names = {"unit", "sha256"} | (set(FLAGS) if proposed else set())
        require(type(item) is dict and set(item) == names)
        name, digest = item["unit"], item["sha256"]
        require(type(name) is str and re.fullmatch(r"[a-z][a-z0-9-]{0,49}", name))
        require(type(digest) is str and re.fullmatch("[0-9a-f]{64}", digest))
        require(name not in result)
        if proposed:
            require(all(type(item[flag]) is bool for flag in FLAGS))
        result[name] = item
    return result


def blocked(reason):
    return {"status": "blocked", "reason": reason, "candidate": [], "review": [], "unchanged": []}


def plan(manifest):
    try:
        require(type(manifest) is dict)
        require(set(manifest) == {"schema", "published", "proposed"} | set(GATES))
        require(type(manifest["schema"]) is int and manifest["schema"] == 1)
        require(all(type(manifest[gate]) is bool for gate in GATES))
        old = index(manifest["published"], False)
        new = index(manifest["proposed"], True)
    except ValueError:
        return blocked("invalid_manifest")
    for gate in GATES:
        if not manifest[gate]:
            return blocked(gate)
    candidate, review, unchanged = [], [], []
    for name in sorted(set(old) | set(new)):
        row = new.get(name)
        if row is None:
            review.append({"unit": name, "reason": "missing_unit"})
        elif row["boundary_changed"]:
            review.append({"unit": name, "reason": "boundary_changed"})
        elif not row["rights_clear"]:
            review.append({"unit": name, "reason": "rights_unclear"})
        elif not row["checks_pass"]:
            review.append({"unit": name, "reason": "verification_needed"})
        elif not row["implemented"]:
            review.append({"unit": name, "reason": "evidence_needed"})
        elif name in old and old[name]["sha256"] == row["sha256"]:
            unchanged.append(name)
        elif not row["material"]:
            if name in old:
                unchanged.append(name)
            else:
                review.append({"unit": name, "reason": "new_without_material"})
        else:
            candidate.append(name)
    status = "review" if review else "candidate" if candidate else "no_change"
    return {"status": status, "reason": "classified", "candidate": candidate,
            "review": review, "unchanged": unchanged}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stdin", action="store_true", help="accept a sanitized manifest instead of the example")
    args = parser.parse_args()
    try:
        raw = (sys.stdin.buffer.read(512 * 1024 + 1) if args.stdin else
               Path(__file__).with_name("manifest.example.json").read_bytes())
        result = plan(decode(raw))
    except (ValueError, RecursionError):
        result = blocked("invalid_manifest")
    print(json.dumps(result, indent=2))
    return {"no_change": 0, "candidate": 0, "review": 1, "blocked": 2}[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
