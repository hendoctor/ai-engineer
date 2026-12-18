"use strict";

// These three closed sets of options are fictional. The page has no external inputs.
const byId = id => document.getElementById(id);
const yesNo = [true, false];
const build = ["build-c", "build-b", "unknown"];
const positions = ["verified", "unchanged", "pending", "failed", "missing"];
const decision = (decision, reason, result = {}) => ({decision, reason, result});
const releaseFields = [
  ["scope_ok", "Correct environment", yesNo, true],
  ["checks", "Required checks", build, "build-c"],
  ["accepted", "Acceptance tests", build, "build-c"],
  ["merged", "Merged revision", build, "build-c"],
  ["deployed", "Deployment receipt", build, "build-c"],
  ["served", "Served revision", build, "build-b"],
  ["probe", "Feature test", ["pass", "fail", "untested"], "pass"],
];
const cases = {
  "release-proof": {
    title: "Trace the release",
    context: "The intended revision is build-c. Check the first place where the evidence differs.",
    challenge: "Match the served revision to build-c, then mark the feature test untested. How far can the claim go?",
    fields: releaseFields,
    input: ({scope_ok, ...rest}) => ({scope_ok, target: "build-c", ...rest}),
    solve(d) {
      if (!d.scope_ok) return decision("blocked", "identity_gap");
      for (const [stage] of releaseFields.slice(1, 6)) {
        if (d[stage] !== d.target) return decision("review", "release_gap", {stage});
      }
      if (d.probe !== "pass") return decision("review", "behavior_open", {probe: d.probe});
      return decision("propose", "verified_observation", {target: d.target, probe: d.probe});
    },
  },
  "checkpoint-review": {
    title: "Find the safe boundary",
    context: "The notebook is confirmed through item 4. The current window ends at item 7.",
    challenge: "Confirm item 6, then remove item 5. Look at the earliest position you must revisit.",
    fields: [
      ["5", "Item 5", positions, "verified"],
      ["6", "Item 6", positions, "pending"],
      ["7", "Item 7", positions, "unchanged"],
    ],
    input: values => ({
      destination: "notes", baseline: 4, cutoff: 7,
      items: [5, 6, 7].filter(n => values[n] !== "missing").map(n => ({position: n, state: values[n]})),
    }),
    solve(d) {
      for (let i = d.baseline + 1; i <= d.cutoff; ++i) {
        const item = d.items.find(x => x.position === i);
        if (!item || !["verified", "unchanged"].includes(item.state)) {
          return decision("review", "resume_needed", {safe_through: i - 1, resume_at: i});
        }
      }
      return decision("propose", "checkpoint", {destination: d.destination, safe_through: d.cutoff});
    },
  },
  "draft-reply": {
    title: "Review a reply",
    context: "A reader asks for the square preview size. One accurate answer is available. No mailbox is connected.",
    challenge: "Try an uncertain previous save with an otherwise valid request. Then confirm a draft already exists.",
    fields: [
      ["scope_ok", "Correct mailbox", yesNo, true],
      ["current", "Latest conversation", yesNo, true],
      ["inbound", "Incoming message", yesNo, true],
      ["human", "Human author", yesNo, true],
      ["owed", "Reply owed", yesNo, true],
      ["resolved", "Already answered", yesNo, false],
      ["route_ok", "Verified reply route", yesNo, true],
      ["draft", "Prior draft", ["none", "exists", "uncertain"], "none"],
    ],
    input: values => ({...values, approved_line: "The square preview is 640 pixels on each side. Would a landscape version help?"}),
    solve(d) {
      if (!d.scope_ok || !d.current) return decision("blocked", "source_uncertain");
      if (!d.inbound || !d.human || !d.owed || d.resolved) return decision("skip", "no_reply");
      if (d.draft === "exists") return decision("skip", "draft_exists");
      if (d.draft === "uncertain") return decision("blocked", "inspect_drafts");
      if (!d.route_ok) return decision("review", "check_reply");
      return decision("propose", "reply_ready", {text: d.approved_line, unsent: true});
    },
  },
};
const explanations = {
  identity_gap: "Verify the environment before comparing revisions.",
  release_gap: "The first mismatch is at the stage shown below. Inspect that stage before interpreting later results.",
  behavior_open: "The revisions agree. The feature still lacks a passing test on this build.",
  verified_observation: "The selected evidence supports the observed feature on this build. Other behaviors remain outside this check.",
  resume_needed: "A gap breaks the sequence. Keep the later receipts and resume at the first unresolved item.",
  checkpoint: "The entire window is accounted for. This boundary is a proposal only.",
  source_uncertain: "Check the mailbox and latest conversation before reviewing a reply.",
  no_reply: "The current evidence gives no reason to prepare a reply.",
  draft_exists: "Leave the existing draft untouched.",
  inspect_drafts: "Check the destination before another attempt. The prior outcome is uncertain.",
  check_reply: "Verify the intended recipient before using the approved line.",
  reply_ready: "The proposed answer is ready for a human reader. It remains unsent.",
};
let active = "release-proof";
let values = {};

function renderDecision() {
  const data = cases[active].input(values);
  const output = cases[active].solve(data);
  byId("verdict").textContent = {blocked: "Blocked", review: "Review", propose: "Propose", skip: "Skip"}[output.decision];
  byId("explanation").textContent = explanations[output.reason];
  document.querySelector(".output").dataset.state = output.decision;
  byId("result").textContent = JSON.stringify(output, null, 2);
  byId("command").textContent = "python3 playbook.py run " + active + " --stdin";
  byId("data").textContent = JSON.stringify(data, null, 2);
}

function loadCase(key) {
  active = key;
  values = {};
  const exercise = cases[key];
  byId("title").textContent = exercise.title;
  byId("context").textContent = exercise.context;
  byId("challenge").textContent = exercise.challenge;
  document.querySelectorAll("nav button").forEach(button => {
    button.setAttribute("aria-pressed", String(button.dataset.case === key));
  });
  const controls = byId("controls");
  controls.replaceChildren();
  for (const [name, text, options, initial] of exercise.fields) {
    const row = document.createElement("div");
    row.className = "field";
    const label = document.createElement("label");
    label.textContent = text;
    const select = document.createElement("select");
    select.id = label.htmlFor = "input-" + name;
    values[name] = initial;
    for (const value of options) {
      const display = value === true ? "Yes" : value === false ? "No" : value;
      select.add(new Option(display, String(value), false, value === initial));
    }
    select.addEventListener("change", () => {
      values[name] = options[select.selectedIndex];
      renderDecision();
    });
    row.append(label, select);
    controls.append(row);
  }
  renderDecision();
}

document.querySelectorAll("nav button").forEach(button => {
  button.addEventListener("click", () => loadCase(button.dataset.case));
});
byId("reset").addEventListener("click", () => loadCase(active));
loadCase(active);
