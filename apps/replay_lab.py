"""A single-worker, in-memory lesson in event delivery and uncertain results."""

from dataclasses import dataclass
import json

from rules import evaluate


@dataclass(frozen=True)
class Event:
    box: str
    thread: str
    version: int


@dataclass(frozen=True)
class Snapshot:
    version: int
    private_line: str
    owed: bool = True
    answered: bool = False
    human: bool = True
    route_verified: bool = True
    existing_draft: bool = False


@dataclass(frozen=True)
class Proposal:
    event: Event
    text: str


class ReviewLab:
    """Two in-memory maps model a private proposal queue and its receipt ledger.

    A delivery operation here is only a Python dictionary assignment. This is
    intentionally a single-worker simulation, with no persistent side effects.
    """

    def __init__(self):
        self.box = "demo"
        self.source = {
            "size": Snapshot(2, "The demo uses a square preview."),
            "file": Snapshot(1, "The sample includes a text file.", existing_draft=True),
        }
        self.queue = {}
        self.pending = {}
        self.confirmed = {}
        self.queue_insertions = 0

    def _inspect(self, event):
        expected = self.pending[event]
        found = self.queue.get((event.box, event.thread))
        if found is None:
            return "uncertain"
        if found != expected:
            return "review_conflict"
        self.confirmed[event] = expected
        del self.pending[event]
        return "verified_preview"

    def reconcile_earlier(self, event):
        """Resolve the receipt of a superseded proposal without making it current."""
        if event.box != self.box or event not in self.pending:
            return "no_pending_receipt"
        current = self.source.get(event.thread)
        if current is None or current.version <= event.version:
            return "inspect_current"
        result = self._inspect(event)
        return "historical_receipt" if result == "verified_preview" else result

    def handle(self, event, *, pause_after_insert=False):
        if event.box != self.box:
            return "scope_mismatch"
        snapshot = self.source.get(event.thread)
        if snapshot is None:
            return "missing_source"
        if event.version != snapshot.version:
            return "stale_event"

        thread = (event.box, event.thread)
        if event in self.confirmed:
            # An absent or altered preview cannot be recreated by replay.
            return "duplicate" if self.queue.get(thread) == self.confirmed[event] else "review_conflict"
        if event in self.pending:
            return self._inspect(event)
        if any((pending.box, pending.thread) == thread for pending in self.pending):
            return "pending_earlier_version"

        # Only the source snapshot supplies facts. The event contains no instructions.
        decision = evaluate("draft-reply", {
            "scope_ok": True,
            "current": True,
            "inbound": True,
            "human": snapshot.human,
            "owed": snapshot.owed,
            "resolved": snapshot.answered,
            "route_ok": snapshot.route_verified,
            "draft": "exists" if snapshot.existing_draft or thread in self.queue else "none",
            "approved_line": snapshot.private_line,
        })
        if decision["decision"] != "propose":
            return decision["reason"]

        proposal = Proposal(event, decision["result"]["text"])
        self.pending[event] = proposal
        self.queue[thread] = proposal
        self.queue_insertions += 1
        if pause_after_insert:
            return "uncertain"
        return self._inspect(event)


def replay():
    lab = ReviewLab()
    latest = Event("demo", "size", 2)
    sequence = [
        (Event("other", "size", 2), False),
        (Event("demo", "size", 1), False),
        (Event("demo", "file", 1), False),
        (latest, True),
        (latest, False),
        (latest, False),
    ]
    steps = []
    for event, pause in sequence:
        outcome = lab.handle(event, pause_after_insert=pause)
        steps.append({"step": len(steps) + 1, "result": outcome, "insertions": lab.queue_insertions})
    return {"simulation": True, "steps": steps, "unresolved": len(lab.pending),
            "verified_previews": len(lab.confirmed), "external_actions": 0}


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
