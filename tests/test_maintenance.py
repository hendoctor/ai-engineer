"""Exercise the private-review classifier using only its fictional public example."""

from copy import deepcopy
from pathlib import Path
import unittest

from maintenance import plan


class ManifestTests(unittest.TestCase):
    def setUp(self):
        path = Path(plan.__file__).with_name("manifest.example.json")
        self.m = plan.decode(path.read_bytes())

    def test_example_is_a_candidate_and_is_not_mutated(self):
        before = deepcopy(self.m)
        got = plan.plan(self.m)
        self.assertEqual(got["status"], "candidate")
        self.assertEqual(got["candidate"], ["sample-review"])
        self.assertEqual(got["unchanged"], ["sample-gate"])
        self.assertEqual(self.m, before)

    def test_every_global_gate_stops_every_change(self):
        for gate in plan.GATES:
            self.assertEqual(plan.plan(dict(self.m, **{gate: False})), plan.blocked(gate))

    def test_removal_holds_batch_even_with_candidate(self):
        del self.m["proposed"][0]
        got = plan.plan(self.m)
        self.assertEqual(got["status"], "review")
        self.assertEqual(got["review"], [{"unit": "sample-gate", "reason": "missing_unit"}])
        self.assertEqual(got["candidate"], ["sample-review"])

    def test_noop_and_cosmetic_cases(self):
        self.m["proposed"].pop()
        self.assertEqual(plan.plan(self.m)["status"], "no_change")
        self.m["proposed"][0]["sha256"] = "c" * 64
        self.assertEqual(plan.plan(self.m)["status"], "no_change")
        self.m["proposed"][0]["material"] = True
        self.assertEqual(plan.plan(self.m)["status"], "candidate")

    def test_holds_precede_byte_comparison(self):
        self.m["proposed"].pop()
        for flag in ("implemented", "checks_pass", "rights_clear", "boundary_changed"):
            case = deepcopy(self.m)
            case["proposed"][0][flag] = flag == "boundary_changed"
            self.assertEqual(plan.plan(case)["status"], "review", flag)

    def test_rejects_duplicate_keys_units_unknown_fields_and_invalid_digests(self):
        with self.assertRaises(ValueError):
            plan.decode(b'{"schema":1,"schema":1}')
        with self.assertRaises(ValueError):
            plan.decode(b" " * (512 * 1024 + 1))
        for change in [
            {"schema": True}, {"extra": "x"}, {"published": [self.m["published"][0]] * 2},
            {"published": [{"unit": "../sample", "sha256": "d" * 64}]},
            {"published": [{"unit": "sample", "sha256": "d" * 63}]},
            {"proposed": [dict(self.m["proposed"][0], rights_clear=1)]},
            {"proposed": [dict(self.m["proposed"][0], source="omitted")]},
        ]:
            result = plan.plan(dict(self.m, **change))
            self.assertEqual(result, plan.blocked("invalid_manifest"))

    def test_readback_stops_empty_updates(self):
        self.m["published"] = [{k: row[k] for k in ("unit", "sha256")} for row in self.m["proposed"]]
        self.assertEqual(plan.plan(self.m)["status"], "no_change")
        self.m["previous_result_known"] = False
        self.assertEqual(plan.plan(self.m)["status"], "blocked")


if __name__ == "__main__":
    unittest.main()
