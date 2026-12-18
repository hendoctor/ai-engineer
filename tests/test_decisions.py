"""Behavior tests for the sample decisions, including blocked and replay paths."""

from copy import deepcopy
from itertools import permutations, product
import json
import subprocess
import sys
import unittest

import playbook
import rules


class DecisionTests(unittest.TestCase):
    @staticmethod
    def sample(slug):
        return playbook.card(slug)[1]

    def decide(self, slug, **changes):
        data = self.sample(slug)
        data.update(changes)
        original = deepcopy(data)
        result = rules.evaluate(slug, data)
        self.assertEqual(data, original)
        return result

    def test_all_published_results(self):
        for slug in playbook.catalog():
            with self.subTest(slug=slug):
                _, data, want = playbook.card(slug)
                got = rules.evaluate(slug, data)
                self.assertEqual(got, want)
                self.assertEqual(set(got), {"decision", "reason", "result"})
                self.assertNotEqual(got, rules.invalid())
                self.assertEqual(got, rules.evaluate(slug, data))

    def test_every_missing_field_and_unknown_field_blocks(self):
        for slug in playbook.catalog():
            sample = self.sample(slug)
            for name in sample:
                with self.subTest(slug=slug, field=name):
                    incomplete = {k: v for k, v in sample.items() if k != name}
                    self.assertEqual(rules.evaluate(slug, incomplete), rules.invalid())
                    self.assertEqual(rules.evaluate(slug, dict(sample, **{name: None})), rules.invalid())
            self.assertEqual(rules.evaluate(slug, dict(sample, extra=True)), rules.invalid())
            for wrong in [None, [], 1, True, "sample"]:
                self.assertEqual(rules.evaluate(slug, wrong), rules.invalid())

    def test_all_boolean_fields_reject_truthy_strings(self):
        for slug in playbook.catalog():
            data = self.sample(slug)
            for key, value in data.items():
                if type(value) is bool:
                    with self.subTest(slug=slug, field=key):
                        self.assertEqual(self.decide(slug, **{key: "false"}), rules.invalid())

    def test_inbox_all_gates(self):
        keys = "scope_ok current inbound human owed resolved route_ok".split()
        count = 0
        for flags in product([True, False], repeat=len(keys)):
            values = dict(zip(keys, flags))
            for draft in ["none", "exists", "uncertain"]:
                result = self.decide("draft-reply", draft=draft, **values)
                if result["decision"] == "propose":
                    count += 1
                    self.assertEqual(flags, (True, True, True, True, True, False, True))
                    self.assertEqual(draft, "none")
                    self.assertTrue(result["result"]["unsent"])
                else:
                    self.assertEqual(result["result"], {})
        self.assertEqual(count, 1)

    def test_observations_and_replays(self):
        cases = [
            ("draft-reply", {"draft": "uncertain"}, "blocked", "inspect_drafts"),
            ("draft-reply", {"approved_line": "unknown"}, "review", "check_reply"),
            ("request-gate", {"state": "pending"}, "blocked", "reconcile_first"),
            ("request-gate", {"state": "resolved"}, "skip", "duplicate"),
            ("request-gate", {"scope": "change"}, "review", "authority_required"),
            ("request-gate", {"exact_match": False}, "blocked", "identity_gap"),
            ("reply-watch", {"expired": True}, "review", "cutoff"),
            ("reply-watch", {"kind": "bounce"}, "review", "delivery_issue"),
            ("reply-watch", {"kind": "ack"}, "skip", "waiting"),
            ("reply-watch", {"missing": ["offline-mode"]}, "review", "incomplete"),
            ("post-review", {"audience": "internal"}, "blocked", "rights_gap"),
            ("post-review", {"qualified": False}, "review", "qualify_claim"),
            ("post-review", {"already_used": True}, "skip", "duplicate"),
            ("option-compare", {"closed": True, "complete": False}, "skip", "cutoff"),
            ("repo-intake", {"observed": "mirror"}, "blocked", "identity_gap"),
            ("repo-intake", {"queued": True}, "skip", "duplicate"),
            ("repo-intake", {"baseline_known": False}, "review", "baseline_needed"),
            ("maintenance-pass", {"busy": True}, "skip", "occupied"),
            ("maintenance-pass", {"overlaps": True}, "review", "overlapping_change"),
            ("maintenance-pass", {"reproduced": False}, "review", "needs_reproduction"),
            ("maintenance-pass", {"risk": "unknown"}, "review", "risk_review"),
            ("maintenance-pass", {"regression_ready": False}, "review", "test_needed"),
            ("ci-rollup", {"complete": False}, "blocked", "partial_history"),
            ("dependency-drift", {"offered": "3.0.0"}, "review", "compatibility_review"),
            ("dependency-drift", {"offered": "2.9.4"}, "skip", "aligned"),
            ("dependency-drift", {"offered": "2.8.9"}, "review", "older_offer"),
            ("pr-digest", {"events": []}, "skip", "no_activity"),
            ("activity-proof", {"fresh": False}, "blocked", "coverage_gap"),
            ("launch-brief", {"rights_checked": False}, "blocked", "scope_gap"),
            ("qa-gate", {"complete": False}, "blocked", "coverage_gap"),
            ("release-proof", {"served": "build-c", "probe": "fail"}, "review", "behavior_open"),
            ("domain-proof", {"certificate": True}, "propose", "site_observed"),
            ("handoff-drill", {"sandbox": False}, "blocked", "unsafe_drill"),
            ("handoff-drill", {"restored": False}, "review", "restore_first"),
            ("handoff-watch", {"reported": True}, "skip", "duplicate"),
            ("handoff-watch", {"verified": True}, "propose", "receipt_ready"),
            ("knowledge-update", {"observed": "proposed"}, "skip", "unchanged"),
            ("knowledge-update", {"conflict": True}, "review", "reconcile_sources"),
            ("knowledge-update", {"protected": True}, "review", "preserve_edit"),
            ("note-snapshot", {"existing": "same"}, "skip", "duplicate"),
            ("note-snapshot", {"existing": "different"}, "review", "preserve_edit"),
            ("note-snapshot", {"existing": "uncertain"}, "blocked", "inspect_destination"),
            ("field-refresh", {"same_revision": False}, "blocked", "reread_record"),
            ("weekly-review", {"complete": False}, "blocked", "partial_history"),
            ("priority-list", {"items": []}, "skip", "no_open_items"),
            ("discovery-brief", {"findings": []}, "skip", "no_signal"),
            ("supply-plan", {"available": 25}, "skip", "covered"),
            ("supply-plan", {"stock_verified": False}, "review", "count_stock"),
            ("opportunity-review", {"complete": False}, "blocked", "partial_history"),
        ]
        for slug, changes, decision, reason in cases:
            with self.subTest(slug=slug, reason=reason):
                result = self.decide(slug, **changes)
                self.assertEqual((result["decision"], result["reason"]), (decision, reason))

    def test_first_release_gap_wins(self):
        stages = rules.RELEASE_STAGES.split()
        verified = 0
        for stages_set in product(["build-c", "unknown", "build-b"], repeat=len(stages)):
            for probe in ("pass", "fail", "untested"):
                for scope in (True, False):
                    result = self.decide("release-proof", **dict(zip(stages, stages_set)),
                                         scope_ok=scope, probe=probe)
                    gaps = [name for name, value in zip(stages, stages_set) if value != "build-c"]
                    if not scope:
                        self.assertEqual(result["decision"], "blocked")
                    elif gaps:
                        self.assertEqual(result["result"]["stage"], gaps[0])
                    elif probe != "pass":
                        self.assertEqual(result["reason"], "behavior_open")
                    else:
                        self.assertEqual(result["reason"], "verified_observation")
                        verified += 1
        self.assertEqual(verified, 1)

    def test_resume_boundary_for_every_small_window(self):
        for states in product(["verified", "unchanged", "pending", "failed", None], repeat=3):
            rows = [{"position": i, "state": state} for i, state in enumerate(states, 5) if state]
            expected = 4
            for state in states:
                if state not in ("verified", "unchanged"):
                    break
                expected += 1
            got = self.decide("checkpoint-review", items=rows[::-1])
            self.assertEqual(got["result"]["safe_through"], expected)
            self.assertEqual(got["decision"], "propose" if expected == 7 else "review")
            if expected < 7:
                self.assertEqual(got["result"]["resume_at"], expected + 1)

    def test_out_of_order_and_stale_builds(self):
        for slug, key in [("ci-rollup", "runs"), ("pr-digest", "events")]:
            sample = self.sample(slug)[key]
            for order in permutations(sample):
                self.assertEqual(self.decide(slug, **{key: list(order)}), self.decide(slug))
        runs = self.sample("ci-rollup")["runs"]
        runs[-1]["revision"] = "r2"
        self.assertEqual(self.decide("ci-rollup", runs=runs)["reason"], "checks_clear")
        runs[1]["status"] = "fail"
        self.assertEqual(self.decide("ci-rollup", runs=runs)["result"]["failed"], ["parser"])
        self.assertEqual(self.decide("ci-rollup", runs=runs + [runs[-1]]), rules.invalid())

    def test_conflicts_failed_surfaces_and_locked_fields(self):
        rows = self.sample("activity-proof")["rows"]
        rows[1]["kind"] = "automation"
        self.assertEqual(self.decide("activity-proof", rows=rows), rules.invalid())
        probes = self.sample("qa-gate")["probes"]
        probes[1].update(revision="build-b", outcome="fail")
        self.assertEqual(self.decide("qa-gate", probes=probes)["result"], {"failed": ["phone"], "untested": []})
        fields = self.sample("field-refresh")["fields"]
        fields[1]["new"] = fields[1]["old"]
        self.assertEqual(self.decide("field-refresh", fields=fields)["result"], {"eligible": ["stage"], "hold": []})

    def test_priority_ties_and_pack_rounding(self):
        items = [{"ref": ref, "state": "open", "confirmed": True, "urgency": 2, "impact": 3}
                 for ref in ["d", "a", "c", "b"]]
        self.assertEqual(self.decide("priority-list", items=items)["result"]["refs"], ["a", "b", "c"])
        for count, pack in product(range(1, 19), range(1, 8)):
            result = self.decide("supply-plan", needs=[count], available=2, reserved=2, pack=pack)["result"]
            self.assertGreaterEqual(result["surplus"], 0)
            self.assertLess(result["surplus"], pack)
            self.assertEqual(result["packs"] * pack - result["surplus"], count)

    def test_bad_shapes_and_bounds(self):
        for slug, changes in [
            ("request-gate", {"ref": "unknown"}),
            ("draft-reply", {"approved_line": "Line one\nLine two"}),
            ("note-snapshot", {"day": "2031-02-29"}),
            ("checkpoint-review", {"baseline": 8}),
            ("dependency-drift", {"offered": "2.01.4"}),
            ("supply-plan", {"pack": True}),
            ("supply-plan", {"pack": 0}),
            ("supply-plan", {"needs": [1] * 101}),
            ("supply-plan", {"reserved": 8}),
            ("reply-watch", {"missing": ["a", "a"]}),
            ("launch-brief", {"routes": []}),
            ("release-proof", {"target": "unknown"}),
            ("qa-gate", {"required": []}),
        ]:
            with self.subTest(slug=slug, changes=changes):
                self.assertEqual(self.decide(slug, **changes), rules.invalid())

    def test_cli_bad_json_returns_no_input(self):
        for body in (b'{"a":1,"a":2}', b'[]', b'\xff', b'{}' + b' ' * 65535, b'NaN', b'[' * 1100):
            run = subprocess.run([sys.executable, "-B", str(playbook.ROOT / "playbook.py"),
                                  "prompt", "draft-reply", "--stdin"], capture_output=True, input=body)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(json.loads(run.stdout), rules.invalid())
            self.assertEqual(run.stderr, b"")


if __name__ == "__main__":
    unittest.main()
