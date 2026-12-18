"""Schedule previews are fixed examples. They have no access to a live scheduler."""

import unittest

import playbook
from schedule_preview import preview


class ScheduleTests(unittest.TestCase):
    def run_example(self, slug, day="2032-04-12"):
        return preview(playbook.catalog()[slug]["example_schedule"], day)

    def test_catalog(self):
        for slug, entry in playbook.catalog().items():
            with self.subTest(slug=slug):
                result = preview(entry["example_schedule"])
                self.assertEqual(result["example"]["zone"], "UTC")
                self.assertLessEqual(len(result["first_eight"]), 8)
                self.assertEqual(result["first_eight"], sorted(set(result["first_eight"])))
                if result["mode"] == "await_event":
                    self.assertEqual(result["first_eight"], [])
                    self.assertIsNone(result["occurrences"])

    def test_workweek_and_three_check_stop(self):
        weekdays = self.run_example("maintenance-pass")
        self.assertEqual(weekdays["occurrences"], 5)
        self.assertEqual(weekdays["first_eight"][0], "2032-04-12T10:10Z")
        self.assertEqual(weekdays["first_eight"][-1], "2032-04-16T10:10Z")
        self.assertEqual(self.run_example("option-compare")["occurrences"], 3)
        self.assertEqual(self.run_example("handoff-watch")["occurrences"], 1)

    def test_event_and_relative_delay(self):
        event = self.run_example("domain-proof")
        self.assertEqual(event["mode"], "await_event")
        self.assertEqual(event["example"]["delay_minutes"], 45)
        self.assertEqual(self.run_example("request-gate")["example"]["window_minutes"], 30)

    def test_interval_and_new_year(self):
        case = self.run_example("draft-reply", "2031-12-29")
        self.assertEqual(case["end_exclusive"], "2032-01-05")
        self.assertEqual(case["first_eight"][:2], ["2031-12-29T07:20Z", "2031-12-29T08:50Z"])
        self.assertEqual(case["occurrences"], 108)
        self.assertEqual(self.run_example("knowledge-update", "2032-02-29")["occurrences"], 7)

    def test_no_silent_fallback(self):
        for data in [
            {"zone": "UTC", "kind": "interval", "at": "07:30", "minutes": 0},
            {"zone": "UTC", "kind": "event"},
            {"zone": "UTC", "kind": "calendar", "at": "06:40", "days": "177"},
            {"zone": "UTC", "kind": "calendar", "at": "25:00", "days": "12"},
            {"zone": "unknown", "kind": "event", "event": "signal"},
        ]:
            with self.assertRaises(ValueError):
                preview(data)
        for date in ["2031-02-29", "invalid", "9999-12-31"]:
            with self.assertRaises(ValueError):
                self.run_example("qa-gate", date)


if __name__ == "__main__":
    unittest.main()
