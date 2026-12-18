"""Exercises for event deduplication and ambiguous readback."""

from dataclasses import replace
import unittest

from apps.replay_lab import Event, ReviewLab, replay


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.lab = ReviewLab()
        self.latest = Event("demo", "size", 2)

    def test_six_steps_and_one_insert(self):
        result = replay()
        self.assertEqual([s["result"] for s in result["steps"]],
                         ["scope_mismatch", "stale_event", "draft_exists",
                          "uncertain", "verified_preview", "duplicate"])
        self.assertEqual([s["insertions"] for s in result["steps"]], [0, 0, 0, 1, 1, 1])
        self.assertEqual(result["external_actions"], 0)
        self.assertEqual(result["verified_previews"], 1)
        self.assertEqual(result["unresolved"], 0)

    def test_replayed_uncertainty_never_creates_another_record(self):
        self.assertEqual(self.lab.handle(self.latest, pause_after_insert=True), "uncertain")
        self.lab.queue.clear()
        for _ in range(5):
            self.assertEqual(self.lab.handle(self.latest), "uncertain")
        self.assertEqual(self.lab.queue_insertions, 1)
        self.assertIn(self.latest, self.lab.pending)

    def test_new_version_cannot_overtake_pending_one(self):
        self.lab.handle(self.latest, pause_after_insert=True)
        self.lab.source["size"] = replace(self.lab.source["size"], version=3)
        self.assertEqual(self.lab.handle(replace(self.latest, version=3)), "pending_earlier_version")
        self.assertEqual(self.lab.queue_insertions, 1)

    def test_late_receipt_does_not_replace_the_prior_proposal(self):
        self.lab.handle(self.latest, pause_after_insert=True)
        self.lab.source["size"] = replace(self.lab.source["size"], version=3)
        self.assertEqual(self.lab.reconcile_earlier(self.latest), "historical_receipt")
        self.assertEqual(self.lab.handle(replace(self.latest, version=3)), "draft_exists")
        self.assertEqual(self.lab.queue_insertions, 1)

    def test_operator_changes_survive_a_replay(self):
        for pause in [True, False]:
            lab = ReviewLab()
            lab.handle(self.latest, pause_after_insert=pause)
            key = ("demo", "size")
            lab.queue[key] = replace(lab.queue[key], text="Revised manually.")
            self.assertEqual(lab.handle(self.latest), "review_conflict")
            self.assertEqual(lab.queue[key].text, "Revised manually.")
            self.assertEqual(lab.queue_insertions, 1)

    def test_unknown_recipient_and_resolved_request(self):
        self.lab.source["size"] = replace(self.lab.source["size"], route_verified=False)
        self.assertEqual(self.lab.handle(self.latest), "check_reply")
        self.lab.source["size"] = replace(self.lab.source["size"], answered=True)
        self.assertEqual(self.lab.handle(self.latest), "no_reply")
        self.assertEqual(self.lab.queue_insertions, 0)


if __name__ == "__main__":
    unittest.main()
