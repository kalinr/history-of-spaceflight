"""
Which events go into which output.

Every event stays in the data forever; leaving one out is a soft delete. Two things
decide where an event appears (see docs/SCHEMA.md, "Choosing what each output includes"):

1. Its `tier`, 0 to 6. Each output in data/outputs.yaml has a `min_tier` and takes every
   event at or above it, so the outputs nest: 6 book, 5 video, 4 PDF, 3 web, 2 text,
   1 tweets, 0 not used anywhere.
2. Its `outputs` exceptions, e.g. `outputs: {video: drop}` or `outputs: {book: keep}`,
   which beat the tier for that one output. These should be rare.

Every output builder (text, web, PDF, print book, video, tweets) should pick its events
through `included()` so the rules live in exactly one place.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUTPUTS_FILE = ROOT / "data" / "outputs.yaml"

TIERS = range(0, 7)            # 0 = not used anywhere ... 6 = the most selective output
EXCEPTION_VALUES = ("keep", "drop")


def load_outputs(path=OUTPUTS_FILE):
    """Output name -> rule dict, e.g. {"book": {"name": "Print book", "min_tier": 6}}."""
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def included(ev, output, outputs):
    """True if the event appears in this output.

    The event's own exception for this output wins (`outputs: {video: drop}`).
    Otherwise it's in if its tier is at least the output's min_tier.
    """
    override = (ev.get("outputs") or {}).get(output)
    if override:
        return override == "keep"
    return ev.get("tier", 0) >= outputs[output]["min_tier"]


def tier_label(tier, outputs):
    """'6 Book', '2 Text', '0 Not used': the tier plus the output(s) that start there."""
    if tier == 0:
        return "0 Not used"
    names = [short_name(o) for o, rule in outputs.items() if rule["min_tier"] == tier]
    return f"{tier} {'/'.join(names)}" if names else str(tier)


def short_name(output):
    return {"pdf": "PDF"}.get(output, output.capitalize())


def validate_outputs(outputs):
    """Problems with data/outputs.yaml itself."""
    problems = []
    if not outputs:
        problems.append("data/outputs.yaml: no outputs defined")
    for name, rule in (outputs or {}).items():
        if (rule or {}).get("min_tier") not in TIERS or rule["min_tier"] == 0:
            problems.append(f"data/outputs.yaml: {name}: min_tier must be a whole number from 1 to 6")
    return problems


def validate_event(ev, outputs, where):
    """Problems with one event's tier and outputs fields."""
    problems = []
    if ev.get("tier") not in TIERS:
        problems.append(f"{where}: tier must be a whole number from 0 to 6")
    if "status" in ev:
        problems.append(f"{where}: 'status' was replaced by tiers 0-6 (tier 0 = not used); remove it")
    exceptions = ev.get("outputs")
    if exceptions is not None:
        if not isinstance(exceptions, dict):
            problems.append(f"{where}: outputs must be a map like {{video: drop}}")
        else:
            for name, value in exceptions.items():
                if name not in outputs:
                    problems.append(f"{where}: outputs: unknown output {name!r} (see data/outputs.yaml)")
                if value not in EXCEPTION_VALUES:
                    problems.append(f"{where}: outputs: {name} must be keep or drop")
    return problems
