"""
Which events go into which output.

Every event stays in the data forever. Leaving one out is a soft delete, decided by
three things (see docs/SCHEMA.md, "Choosing what each output includes"):

1. The event's `status`: keep | maybe | drop. Missing means "not reviewed yet",
   which counts as keep so drafts don't empty out while the review is underway.
2. The output's default rule in data/outputs.yaml (for now: which tiers it takes).
3. The event's own `outputs` exceptions, e.g. `outputs: {book: drop}`, which beat both.

Every output builder (text, web, PDF, print book, video, tweets) should pick its
events through `included()` so the rules live in exactly one place.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUTPUTS_FILE = ROOT / "data" / "outputs.yaml"

STATUSES = ("keep", "maybe", "drop")


def load_outputs(path=OUTPUTS_FILE):
    """Output name -> rule dict, e.g. {"book": {"name": "Print book", "tiers": [1]}}."""
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def review_status(ev):
    """The event's own editorial call, or None if it hasn't been reviewed yet."""
    return ev.get("status")


def placement(ev, output, outputs):
    """Where this event stands for one output: "keep", "maybe" or "drop".

    Order of precedence, first match wins:
      1. the event's own exception for this output (`outputs: {book: drop}`)
      2. `status: drop` removes it everywhere
      3. the output's tier rule in data/outputs.yaml
      4. the event's status (keep or maybe; unreviewed counts as keep)

    Because (1) comes first, an exception can also bring a dropped event back into a
    single output: `status: drop` plus `outputs: {tweets: keep}` means tweets only.
    """
    override = (ev.get("outputs") or {}).get(output)
    if override:
        return override
    status = review_status(ev) or "keep"
    if status == "drop":
        return "drop"
    if ev.get("tier") not in outputs[output].get("tiers", [1, 2, 3]):
        return "drop"
    return status


def included(ev, output, outputs, draft=False):
    """True if the event appears in this output.

    Final builds take only "keep". Draft builds also take "maybe" (the builder should
    mark those visibly) so undecided events can be judged in context.
    """
    p = placement(ev, output, outputs)
    return p == "keep" or (draft and p == "maybe")


def validate_outputs(outputs):
    """Problems with data/outputs.yaml itself."""
    problems = []
    if not outputs:
        problems.append("data/outputs.yaml: no outputs defined")
    for name, rule in (outputs or {}).items():
        tiers = (rule or {}).get("tiers")
        if not isinstance(tiers, list) or not tiers or not set(tiers) <= {1, 2, 3}:
            problems.append(f"data/outputs.yaml: {name}: tiers must be a non-empty list drawn from 1, 2, 3")
    return problems


def validate_event(ev, outputs, where):
    """Problems with one event's status and outputs fields."""
    problems = []
    status = ev.get("status")
    if status is not None and status not in STATUSES:
        problems.append(f"{where}: status must be keep, maybe or drop (or left out until reviewed)")
    exceptions = ev.get("outputs")
    if exceptions is not None:
        if not isinstance(exceptions, dict):
            problems.append(f"{where}: outputs must be a map like {{book: drop}}")
        else:
            for name, value in exceptions.items():
                if name not in outputs:
                    problems.append(f"{where}: outputs: unknown output {name!r} (see data/outputs.yaml)")
                if value not in STATUSES:
                    problems.append(f"{where}: outputs: {name} must be keep, maybe or drop")
    return problems
