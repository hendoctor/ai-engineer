"""Reference decisions for synthetic inputs. No model, network, clock or persistence."""

from datetime import date
import re


class BadInput(ValueError):
    """Reject uncertain data instead of applying implicit defaults."""


def require(condition):
    if not condition:
        raise BadInput()


def obj(data, *specs):
    """Exact shapes. Field names within a single spec share a validator."""
    names = set()
    require(type(data) is dict)
    for names_string, validate in specs:
        for name in names_string.split():
            require(name in data and name not in names)
            names.add(name)
            validate(data[name])
    require(set(data) == names)


def flag(v):
    require(type(v) is bool)


def integer(v):
    require(type(v) is int and 0 <= v <= 1_000_000)


def positive(v):
    integer(v)
    require(v > 0)


def score(v):
    integer(v)
    require(v <= 5)


def token(v):
    require(type(v) is str and re.fullmatch(r"[a-z][a-z0-9-]{0,39}", v))


def alias(v):
    token(v)
    require(v != "unknown")


def copy_line(v):
    require(type(v) is str and v == v.strip() and re.fullmatch(r"[A-Za-z0-9 .,!?()'-]{1,240}", v))
    require(any(c.isalpha() for c in v))


def iso_day(v):
    require(type(v) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", v))
    date.fromisoformat(v)


def version(v):
    part = r"(0|[1-9][0-9]{0,5})"
    require(type(v) is str and re.fullmatch(r"\.".join([part] * 3), v))


def one_of(values):
    return lambda v: require(type(v) is str and v in values.split())


def sequence(validate, *, nonempty=False, key=None):
    def check(values):
        require(type(values) is list and int(nonempty) <= len(values) <= 100)
        seen = set()
        for value in values:
            validate(value)
            if key:
                identity = key(value)
                require(identity not in seen)
                seen.add(identity)

    return check


def aliases(values):
    sequence(alias, key=lambda name: name)(values)


def required(values):
    aliases(values)
    require(values)


def rows(*specs, unique="", nonempty=False):
    identity = None
    if unique:
        def identity(row):
            return tuple(row[k] for k in unique.split())

    return sequence(lambda row: obj(row, *specs), key=identity, nonempty=nonempty)


def outcome(decision, reason, **result):
    return {"decision": decision, "reason": reason, "result": result}


def propose(reason, **result):
    return outcome("propose", reason, **result)


def review(reason, **result):
    return outcome("review", reason, **result)


def skip(reason):
    return outcome("skip", reason)


def block(reason):
    return outcome("blocked", reason)


def invalid():
    return block("invalid_input")


# Messages and writing

def draft_reply(d):
    obj(d, ("scope_ok current inbound human owed resolved route_ok", flag),
        ("draft", one_of("none exists uncertain")), ("approved_line", copy_line))
    if not (d["scope_ok"] and d["current"]):
        return block("source_uncertain")
    if not (d["inbound"] and d["human"] and d["owed"]) or d["resolved"]:
        return skip("no_reply")
    if d["draft"] == "exists":
        return skip("draft_exists")
    if d["draft"] == "uncertain":
        return block("inspect_drafts")
    if not d["route_ok"] or d["approved_line"].lower() == "unknown":
        return review("check_reply")
    return propose("reply_ready", text=d["approved_line"], unsent=True)


def request_gate(d):
    obj(d, ("source_found origin_verified exact_match in_window", flag), ("ref", alias),
        ("state", one_of("new pending resolved uncertain")), ("scope", one_of("read change unknown")))
    if not (d["source_found"] and d["origin_verified"] and d["exact_match"]):
        return block("identity_gap")
    if d["state"] in {"pending", "uncertain"}:
        return block("reconcile_first")
    if d["state"] == "resolved":
        return skip("duplicate")
    if not d["in_window"]:
        return skip("outside_window")
    if d["scope"] != "read":
        return review("authority_required")
    return propose("queue_read", ref=d["ref"], mode="read")


def reply_watch(d):
    obj(d, ("source_ok seen closed expired tested", flag), ("ref", alias),
        ("kind", one_of("ack answer bounce other")), ("missing", aliases))
    if not d["source_ok"]:
        return block("source_uncertain")
    if d["closed"] or d["seen"]:
        return skip("duplicate")
    if d["expired"]:
        return review("cutoff")
    if d["kind"] == "bounce":
        return review("delivery_issue")
    if d["kind"] != "answer":
        return skip("waiting")
    if d["missing"]:
        return review("incomplete", missing=d["missing"])
    return propose("answer_found", ref=d["ref"], evidence="tested" if d["tested"] else "reported")


def post_review(d):
    obj(d, ("source_current rights_checked qualified already_used", flag),
        ("audience", one_of("public internal unknown")), ("version", alias), ("line", copy_line))
    if not d["rights_checked"] or d["audience"] != "public":
        return block("rights_gap")
    if not d["source_current"]:
        return block("stale_source")
    if d["already_used"]:
        return skip("duplicate")
    if not d["qualified"]:
        return review("qualify_claim")
    return propose("preview", version=d["version"], copy=d["line"], publish=False)


def option_compare(d):
    option_rows = rows(("ref", alias), ("setup work", integer), ("comparable", flag), unique="ref")
    obj(d, ("complete closed", flag), ("options", option_rows))
    if d["closed"]:
        return skip("cutoff")
    if not d["complete"]:
        return block("partial_history")
    if len(d["options"]) < 2:
        return skip("waiting")
    missing = [o["ref"] for o in d["options"] if not o["comparable"]]
    if missing:
        return review("missing_terms", refs=missing)
    times = [{"ref": o["ref"], "minutes": o["setup"] + o["work"]} for o in d["options"]]
    return propose("duration_table", rows=sorted(times, key=lambda x: (x["minutes"], x["ref"])))


# Engineering and activity

def repo_intake(d):
    obj(d, ("candidate observed", alias), ("owner_ok scope_ok readable active queued baseline_known", flag))
    if d["candidate"] != d["observed"] or not d["owner_ok"]:
        return block("identity_gap")
    if not (d["scope_ok"] and d["readable"]):
        return block("access_gap")
    if not d["active"]:
        return skip("inactive")
    if d["queued"]:
        return skip("duplicate")
    if not d["baseline_known"]:
        return review("baseline_needed")
    return propose("intake", candidate=d["candidate"], access="read")


def maintenance_pass(d):
    obj(d, ("scope_ok current busy overlaps reproduced regression_ready", flag),
        ("finding", alias), ("risk", one_of("low high unknown")))
    if not (d["scope_ok"] and d["current"]):
        return block("stale_scope")
    if d["busy"]:
        return skip("occupied")
    if d["finding"] == "none":
        return skip("no_finding")
    if d["overlaps"]:
        return review("overlapping_change")
    if not d["reproduced"]:
        return review("needs_reproduction")
    if d["risk"] != "low":
        return review("risk_review")
    if not d["regression_ready"]:
        return review("test_needed")
    return propose("focused_patch", finding=d["finding"], limit=1)


def ci_rollup(d):
    runs = rows(("check revision", alias), ("attempt", positive), ("status", one_of("pass fail pending")),
                unique="check revision attempt")
    obj(d, ("complete", flag), ("target", alias), ("required", required), ("runs", runs))
    if not d["complete"]:
        return block("partial_history")
    latest = {}
    for run in d["runs"]:
        if run["revision"] != d["target"]:
            continue
        name = run["check"]
        if name not in latest or latest[name]["attempt"] < run["attempt"]:
            latest[name] = run
    failed, waiting = [], []
    for name in d["required"]:
        state = latest.get(name, {}).get("status", "pending")
        if state == "fail":
            failed.append(name)
        if state == "pending":
            waiting.append(name)
    if failed or waiting:
        return review("checks_open", failed=failed, waiting=waiting)
    return propose("checks_clear", target=d["target"], count=len(d["required"]))


def dependency_drift(d):
    obj(d, ("package", alias), ("locked offered", version),
        ("lock_verified source_current compatible tests_known", flag))
    if not (d["lock_verified"] and d["source_current"]):
        return block("version_gap")
    before, after = [tuple(map(int, d[name].split("."))) for name in ("locked", "offered")]
    if before == after:
        return skip("aligned")
    if after < before:
        return review("older_offer")
    if before[0] != after[0] or not d["compatible"]:
        return review("compatibility_review")
    if not d["tests_known"]:
        return review("test_needed")
    return propose("upgrade_trial", package=d["package"], before=d["locked"], after=d["offered"])


def pr_digest(d):
    events = rows(("ref", alias), ("sequence", positive), ("state", one_of("open closed merged")),
                  unique="ref sequence")
    obj(d, ("complete", flag), ("events", events))
    if not d["complete"]:
        return block("partial_history")
    if not d["events"]:
        return skip("no_activity")
    current = {}
    for event in sorted(d["events"], key=lambda row: row["sequence"]):
        current[event["ref"]] = event["state"]
    counts = {state: list(current.values()).count(state) for state in ("open", "closed", "merged")}
    return propose("change_counts", **counts)


def activity_proof(d):
    records = rows(("event", alias), ("kind", one_of("human automation unknown")), ("in_window", flag))
    obj(d, ("complete window_ok fresh", flag), ("rows", records))
    seen = {}
    for row in d["rows"]:
        require(seen.setdefault(row["event"], row) == row)
    if not (d["complete"] and d["window_ok"] and d["fresh"]):
        return block("coverage_gap")
    kinds = [row["kind"] for row in seen.values() if row["in_window"]]
    counts = {name: kinds.count(name) for name in ("human", "automation", "unknown")}
    if counts["unknown"]:
        return review("classify_events", **counts)
    return propose("activity_counts", **counts)


# Apps and releases

def launch_brief(d):
    routes = rows(("path", alias), ("copy_ok accessible action_tested", flag), unique="path", nonempty=True)
    obj(d, ("owner_known rights_checked preview_only", flag), ("goal", alias), ("routes", routes))
    if not (d["owner_known"] and d["rights_checked"] and d["preview_only"]):
        return block("scope_gap")
    paths = [r["path"] for r in d["routes"] if not (r["copy_ok"] and r["accessible"] and r["action_tested"])]
    if paths:
        return review("routes_open", paths=paths)
    return propose("preview_review", goal=d["goal"], count=len(d["routes"]))


def qa_gate(d):
    probes = rows(("surface revision", alias), ("outcome", one_of("pass fail untested")),
                  unique="surface revision")
    obj(d, ("target", alias), ("complete", flag), ("required", required), ("probes", probes))
    if not d["complete"]:
        return block("coverage_gap")
    actual = {p["surface"]: p["outcome"] for p in d["probes"] if p["revision"] == d["target"]}
    failed = [s for s in d["required"] if actual.get(s) == "fail"]
    untested = [s for s in d["required"] if actual.get(s, "untested") == "untested"]
    if failed or untested:
        return review("testing_open", failed=failed, untested=untested)
    return propose("acceptance_record", target=d["target"], surfaces=d["required"])


RELEASE_STAGES = "checks accepted merged deployed served"


def release_proof(d):
    obj(d, ("scope_ok", flag), ("target", alias), (RELEASE_STAGES, token),
        ("probe", one_of("pass fail untested")))
    if not d["scope_ok"]:
        return block("identity_gap")
    for stage in RELEASE_STAGES.split():
        if d[stage] != d["target"]:
            return review("release_gap", stage=stage)
    if d["probe"] != "pass":
        return review("behavior_open", probe=d["probe"])
    return propose("verified_observation", target=d["target"], probe=d["probe"])


def domain_proof(d):
    stages = "ownership routing certificate app_match path_works"
    obj(d, ("target_ok", flag), (stages, flag), ("alias", alias))
    if not d["target_ok"]:
        return block("identity_gap")
    for stage in stages.split():
        if not d[stage]:
            return review("domain_gap", stage=stage)
    return propose("site_observed", alias=d["alias"])


def handoff_drill(d):
    stages = "setup preview change_visible independent"
    obj(d, ("project", alias), ("sandbox synthetic second_operator restored", flag), (stages, flag))
    if not (d["sandbox"] and d["synthetic"] and d["second_operator"]):
        return block("unsafe_drill")
    if not d["restored"]:
        return review("restore_first")
    for stage in stages.split():
        if not d[stage]:
            return review("handoff_gap", stage=stage)
    return propose("rehearsal_record", project=d["project"], restored=True)


def handoff_watch(d):
    obj(d, ("ref", alias), ("target_ok reported delivered verified cutoff", flag),
        ("state", one_of("running failed finished")))
    if not d["target_ok"]:
        return block("identity_gap")
    if d["reported"]:
        return skip("duplicate")
    if d["state"] == "failed":
        return review("worker_failed")
    if d["state"] == "running":
        return review("cutoff") if d["cutoff"] else skip("waiting")
    if not (d["delivered"] and d["verified"]):
        return review("inspect_result")
    return propose("receipt_ready", ref=d["ref"])


# Knowledge and planning

def knowledge_update(d):
    obj(d, ("topic previous observed", alias), ("scoped complete primary later conflict protected", flag))
    if not (d["scoped"] and d["complete"]):
        return block("coverage_gap")
    if d["conflict"] or not d["primary"]:
        return review("reconcile_sources")
    if d["previous"] == d["observed"]:
        return skip("unchanged")
    if d["protected"]:
        return review("preserve_edit")
    if not d["later"]:
        return review("stale_evidence")
    return propose("append_revision", topic=d["topic"], before=d["previous"], after=d["observed"])


def checkpoint_review(d):
    states = rows(("position", integer), ("state", one_of("verified unchanged pending failed")),
                  unique="position")
    obj(d, ("destination", alias), ("baseline cutoff", integer), ("items", states))
    require(d["baseline"] <= d["cutoff"])
    status = {item["position"]: item["state"] for item in d["items"]}
    require(all(d["baseline"] < pos <= d["cutoff"] for pos in status))
    if d["baseline"] == d["cutoff"]:
        return skip("unchanged")
    for pos in range(d["baseline"] + 1, d["cutoff"] + 1):
        if status.get(pos) not in {"verified", "unchanged"}:
            return review("resume_needed", safe_through=pos - 1, resume_at=pos)
    return propose("checkpoint", destination=d["destination"], safe_through=d["cutoff"])


def note_snapshot(d):
    obj(d, ("day", iso_day), ("additions", aliases), ("source_ready safe", flag),
        ("existing", one_of("missing same different uncertain")))
    if not (d["source_ready"] and d["safe"]):
        return block("source_gap")
    if d["existing"] == "uncertain":
        return block("inspect_destination")
    if not d["additions"]:
        return skip("unchanged")
    if d["existing"] == "same":
        return skip("duplicate")
    if d["existing"] == "different":
        return review("preserve_edit")
    return propose("dated_note", day=d["day"], topics=d["additions"])


def field_refresh(d):
    fields = rows(("key old new", alias), ("locked newer", flag), unique="key", nonempty=True)
    obj(d, ("scope_ok complete same_revision", flag), ("fields", fields))
    if not (d["scope_ok"] and d["complete"]):
        return block("coverage_gap")
    if not d["same_revision"]:
        return block("reread_record")
    eligible, hold = [], []
    for field in d["fields"]:
        if field["old"] != field["new"]:
            bucket = hold if field["locked"] or not field["newer"] else eligible
            bucket.append(field["key"])
    if hold:
        return review("protected_fields", eligible=eligible, hold=hold)
    if eligible:
        return propose("field_patch", eligible=eligible, hold=hold)
    return skip("unchanged")


def weekly_review(d):
    entries = rows(("ref", alias), ("state", one_of("done decision waiting unchanged")),
                   ("proof", flag), unique="ref")
    obj(d, ("complete", flag), ("entries", entries))
    if not d["complete"]:
        return block("partial_history")
    groups = {"outcomes": [], "decisions": [], "handoffs": [], "gaps": []}
    mapping = {"done": "outcomes", "decision": "decisions", "waiting": "handoffs"}
    for entry in d["entries"]:
        if not entry["proof"]:
            groups["gaps"].append(entry["ref"])
        elif entry["state"] in mapping:
            groups[mapping[entry["state"]]].append(entry["ref"])
    if not any(groups.values()):
        return skip("unchanged")
    if groups["gaps"]:
        return review("verify_week", **groups)
    return propose("week_ready", **groups)


def priority_list(d):
    items = rows(("ref", alias), ("state", one_of("open done delegated scheduled")),
                 ("confirmed", flag), ("urgency impact", score), unique="ref")
    obj(d, ("complete", flag), ("items", items))
    if not d["complete"]:
        return block("coverage_gap")
    eligible = [i for i in d["items"] if i["state"] == "open" and i["confirmed"]]
    if not eligible:
        return skip("no_open_items")
    eligible.sort(key=lambda i: (-i["urgency"], -i["impact"], i["ref"]))
    return propose("shortlist", refs=[i["ref"] for i in eligible[:3]])


def discovery_brief(d):
    findings = rows(("ref", alias), ("primary fresh relevant seen", flag), ("test", token), unique="ref")
    obj(d, ("complete", flag), ("choice", alias), ("findings", findings))
    if not d["complete"]:
        return block("coverage_gap")
    unseen = [x for x in d["findings"] if x["relevant"] and not x["seen"]]
    trials = [{"ref": x["ref"], "test": x["test"]} for x in unseen
              if x["primary"] and x["fresh"] and x["test"] != "unknown"]
    if trials:
        return propose("test_brief", choice=d["choice"], trials=trials[:2])
    return review("evidence_needed") if unseen else skip("no_signal")


def supply_plan(d):
    obj(d, ("selected stock_verified", flag), ("needs", sequence(integer, nonempty=True)),
        ("available reserved", integer), ("pack", positive))
    require(d["reserved"] <= d["available"])
    if not d["selected"]:
        return skip("awaiting_selection")
    if not d["stock_verified"]:
        return review("count_stock")
    shortfall = max(0, sum(d["needs"]) - (d["available"] - d["reserved"]))
    if not shortfall:
        return skip("covered")
    packs = (shortfall + d["pack"] - 1) // d["pack"]
    return propose("supply_estimate", shortfall=shortfall, packs=packs, surplus=packs * d["pack"] - shortfall)


def opportunity_review(d):
    calls = rows(("ref", alias), ("open fit primary seen capacity", flag), unique="ref")
    obj(d, ("complete", flag), ("calls", calls))
    if not d["complete"]:
        return block("partial_history")
    pool = [c for c in d["calls"] if c["open"] and c["fit"] and not c["seen"]]
    eligible = [c["ref"] for c in pool if c["primary"] and c["capacity"]]
    if eligible:
        return propose("opportunity_list", refs=eligible[:3], outreach=False)
    return review("check_fit") if pool else skip("no_signal")


HANDLERS = {
    "draft-reply": draft_reply,
    "request-gate": request_gate,
    "reply-watch": reply_watch,
    "post-review": post_review,
    "option-compare": option_compare,
    "repo-intake": repo_intake,
    "maintenance-pass": maintenance_pass,
    "ci-rollup": ci_rollup,
    "dependency-drift": dependency_drift,
    "pr-digest": pr_digest,
    "activity-proof": activity_proof,
    "launch-brief": launch_brief,
    "qa-gate": qa_gate,
    "release-proof": release_proof,
    "domain-proof": domain_proof,
    "handoff-drill": handoff_drill,
    "handoff-watch": handoff_watch,
    "knowledge-update": knowledge_update,
    "checkpoint-review": checkpoint_review,
    "note-snapshot": note_snapshot,
    "field-refresh": field_refresh,
    "weekly-review": weekly_review,
    "priority-list": priority_list,
    "discovery-brief": discovery_brief,
    "supply-plan": supply_plan,
    "opportunity-review": opportunity_review,
}


def evaluate(slug, data):
    if slug not in HANDLERS:
        return invalid()
    try:
        return HANDLERS[slug](data)
    except (ValueError, RecursionError):
        return invalid()
