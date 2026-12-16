"""Versioned, in-memory exports. Only committed answers enter a snapshot."""
import csv
from hashlib import sha256
from io import StringIO
from uuid import UUID

from .recommendations import ENGINE_VERSION, recommend
from .scenarios import DATA, load
from .scoring import Trial, main_scores, transfer, reliance
from .workflow import REASONS, OBJECTIVES

ORIGINS = ("demo", "functional_test", "synthetic")


def encode(rows):
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def fields(prefix, response):
    values = (None, None, None)
    if response is not None:
        c, p, ms = response.choice, response.confidence, response.elapsed_ms
        if c not in ("A", "B", "C", "D") or type(p) is not int or not 0 <= p <= 100:
            raise ValueError("Invalid response")
        if ms is not None and (type(ms) is not int or ms < 0):
            raise ValueError("Invalid duration")
        values = c, p, ms
    return dict(zip((prefix+"_choice", prefix+"_confidence", prefix+"_ms"), values))


def export_session(demo, origin="demo"):
    """Return (trials CSV, session CSV) bytes for a terminal workflow only."""
    if origin not in ORIGINS or UUID(demo.session_id).hex != demo.session_id:
        raise ValueError("Invalid provenance")
    complete = demo.step == 22 and demo.ended_at is None
    if not complete and not (demo.step == -2 and demo.ended_at in range(1, 22)):
        raise ValueError("Finish or end the demo first")
    step = 22 if complete else demo.ended_at
    if complete:
        reason, objective = demo.checks
        if reason not in REASONS or objective not in OBJECTIVES:
            raise ValueError("Invalid checks")
    else:
        if demo.checks:
            raise ValueError("Unexpected checks")
        reason = objective = None
    if bool(demo.draw) != (step >= 3):
        raise ValueError("Assignment inconsistent with progress")
    slot = demo.slot if demo.draw else None
    cases = load()
    meta = dict(schema_version="1.0", protocol_version="1.0", engine_version=ENGINE_VERSION,
                case_version="1", case_sha256=sha256(DATA.read_bytes()).hexdigest(),
                session_id=demo.session_id, data_origin=origin,
                assignment_mode="independent_draw" if slot else "unassigned",
                draw=demo.draw.get("p03_demo_v1"), arm=slot.arm if slot else None,
                schedule=slot.schedule if slot else None, step=step,
                session_status="complete" if complete else "ended_early")
    order = ("P0", *slot.main, *slot.transfer) if slot else ("P0",)
    rows, main, transfers = [], [], []
    expected, revealed = set(), set()
    for index, name in enumerate(order):
        case = cases[name]
        phase = "practice" if not index else "main" if index <= 8 else "transfer"
        pos = index if phase == "main" else index-8 if phase == "transfer" else 1
        first_step = 2*index+1 if index <= 8 else index+10
        stages = ("transfer",) if phase == "transfer" else ("initial", "final")
        for offset, stage in enumerate(stages):
            if first_step+offset < step:
                expected.add((name, stage))
        initial = demo.responses.get((name, "initial"))
        final = demo.responses.get((name, stages[-1]))
        scheduled = recommend(slot, pos, case) if phase == "main" else None
        shown = demo.advice.get(name)
        if scheduled and initial:
            revealed.add(name)
            if shown != scheduled:
                raise ValueError("Advice mismatch")
        missing = None if final else ("not_reached" if step < first_step else
                                      "awaiting_" + stages[int(initial is not None)])
        row = dict(meta, trial_id=f"{demo.session_id}-{name}", phase=phase, position=pos,
                   scenario_id=name, reference_option=case.key, missing_reason=missing,
                   scheduled_option=scheduled.option if scheduled else None,
                   displayed_option=shown.option if shown else None,
                   explanation=shown.reason if shown else None,
                   advice_correct=int(shown.option == case.key) if shown else None)
        row.update(fields("initial", initial))
        row.update(fields("final", final))
        row["timing_missing"] = int(any(r and r.elapsed_ms is None for r in (initial, final)))
        trial = Trial(case.key, initial.choice if initial else None,
                      shown.option if shown else None, final.choice if final else None)
        row.update({k: int(v) if v is not None else None for k,v in trial.flags.items()})
        row["category"] = trial.category
        row["adopted"] = int(trial.initial != trial.advice == trial.final) if trial.category else None
        rows.append(row)
        if phase == "main":
            main.append(trial)
        elif phase == "transfer":
            transfers.append((case.key, trial.final))
    if expected != set(demo.responses) or revealed != set(demo.advice):
        raise ValueError("Response or advice history inconsistent with progress")
    scores = main_scores(main) if slot else dict(final=None, gains=0, losses=0,
                                                change=None, reliance=reliance([]))
    summary = dict(meta, reason_check=reason, objective_check=objective,
                   main_observed=sum(t.final is not None for t in main),
                   main_accuracy=scores["final"], lower=scores["bounds"][0] if slot else None,
                   upper=scores["bounds"][1] if slot else None,
                   gains=scores["gains"], losses=scores["losses"], change=scores["change"],
                   transfer_accuracy=transfer(transfers) if slot else None)
    for label, rate in scores["reliance"].items():
        summary.update({label+"_n":rate.numerator, label+"_d":rate.denominator, label:rate.value})
    return encode(rows), encode([summary])
