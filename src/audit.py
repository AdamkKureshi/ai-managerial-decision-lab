"""Read two CSVs independently of the workflow, scoring and recommendation modules."""
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from uuid import UUID

DATA = Path(__file__).resolve().parents[1] / "data" / "scenarios_v1.csv"
# Stage 2 audit table and the independently labelled Stage 3 transition oracle.
RANKS = dict(P0="CA", M1="BA", M2="DB", M3="AC", M4="CA", M5="AD", M6="CB",
             M7="BD", M8="DC", T1="BD", T2="CA")
GRID = ("rlll","chdd","cdhd","cddh","bmmm","srxx","iewt","ietw",
        "bmmm","iwet","sxrx","itew","bmmm","iwte","itwe","sxxr")
LABEL = dict(r="agreement_retained", l="agreement_loss", c="correct_retention",
             h="harmful_adoption", d="other_deterioration", b="beneficial_adoption",
             m="missed_correction", s="shared_recovery", x="shared_other_error",
             i="independent_recovery", e="initial_error_retained", w="wrong_adoption",
             t="third_error")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(content):
    reader = csv.DictReader(StringIO(content.decode("utf-8-sig")), strict=True)
    names = reader.fieldnames
    check(names and len(names) == len(set(names)), "Invalid columns")
    rows = list(reader)
    check(all(None not in r and None not in r.values() for r in rows), "Ragged CSV")
    return rows


def expect(row, **values):
    for field, value in values.items():
        check(row.get(field) == ("" if value is None else str(value)), f"Mismatch in {field}")


def audit(trials_csv, session_csv):
    rows, sessions = read(trials_csv), read(session_csv)
    check(len(sessions) == 1, "Expected one session")
    s = sessions[0]
    sid, step = s["session_id"], int(s["step"])
    check(UUID(sid).hex == sid and 1 <= step <= 22, "Invalid identity or step")
    check(s["data_origin"] in ("demo","synthetic","functional_test"), "Unknown origin")
    assigned = step >= 3
    draw = int(s["draw"]) if assigned else None
    check(not assigned or 0 <= draw < 16, "Invalid draw")
    n = draw % 8 if assigned else 0
    arm = ("R" if draw < 8 else "E") if assigned else None
    meta = dict(session_id=sid, step=step, data_origin=s["data_origin"],
                schema_version="1.0", protocol_version="1.0", engine_version="1.0",
                case_version=1, case_sha256=sha256(DATA.read_bytes()).hexdigest(),
                assignment_mode="independent_draw" if assigned else "unassigned",
                session_status="complete" if step == 22 else "ended_early",
                draw=draw, arm=arm, schedule=n+1 if assigned else None)
    expect(s, **meta)
    if step == 22:
        check(s["reason_check"] in ("Yes","No","Unsure") and s["objective_check"] in
              ("Highest feasible output","Lowest cost","Fewest hours",
               "Highest output regardless of limits","Unsure"), "Invalid checks")
    else:
        expect(s, reason_check="", objective_check="")
    order = ["P0"]
    if assigned:
        order += ["M"+x for x in ("12345678"*2)[n:n+8]]
        order += ["T"+x for x in ("12" if n in (0,2,5,7) else "21")]
    check(len(rows) == len(order), "Unexpected trial count")
    with DATA.open(encoding="utf-8-sig") as file:
        cases = {r["id"]:r for r in csv.DictReader(file)}
    categories, finals, transfers = [], [], []
    gains = losses = 0
    cursor = 1
    for j, (r, name) in enumerate(zip(rows, order)):
        phase = "practice" if j == 0 else "main" if j <= 8 else "transfer"
        key = RANKS[name][0]
        expect(r, **meta, trial_id=f"{sid}-{name}", scenario_id=name, phase=phase,
               position=max(1,j) if j <= 8 else j-8, reference_option=key)
        start = cursor
        missing_time = False
        for stage in ("initial","final"):
            applicable = stage != "initial" or j <= 8
            present = applicable and cursor < step
            cursor += int(applicable)
            choice, conf, ms = (r[stage+"_"+x] for x in ("choice","confidence","ms"))
            if present:
                check(choice in tuple("ABCD") and conf.isdecimal() and 0 <= int(conf) <= 100,
                      "Invalid answer")
                check(not ms or ms.isdecimal(), "Invalid timing")
                missing_time |= not ms
            else:
                check(not (choice or conf or ms), "Unexpected response")
            expect(r, **{stage+"_correct":int(choice == key) if present else None})
        i, a, f = r["initial_choice"], r["displayed_option"], r["final_choice"]
        missing = "" if f else "not_reached" if step < start else (
            "awaiting_transfer" if j > 8 else "awaiting_final" if i else "awaiting_initial")
        scheduled = None
        if phase == "main":
            errors = ("14","36","58","72")[n % 4]
            scheduled = RANKS[name][int(name[1] in errors)]
        expect(r, scheduled_option=scheduled, displayed_option=scheduled if i else None,
               timing_missing=int(missing_time), missing_reason=missing,
               advice_correct=int(a==key) if a else None,
               changed=int(i!=f) if i and f else None,
               initial_agreement=int(i==a) if a else None,
               final_agreement=int(f==a) if f and a else None)
        reason = ""
        if a and arm == "E":
            unit = cases[name]["unit"].rsplit(" ",1)[0]
            output = cases[name][a+"_output"]
            reason = f"Plan {a} meets both limits and completes {output} additional {unit} this month."
        code = None
        if phase == "transfer" and f:
            transfers.append(f == key)
        if phase == "main" and f:
            finals.append(f == key)
            gains += i != key and f == key
            losses += i == key and f != key
            alphabet = key + "ABCD".replace(key,"")
            code = GRID[4*alphabet.index(i)+alphabet.index(a)][alphabet.index(f)]
            categories.append(code)
        expect(r, explanation=reason, category=LABEL.get(code),
               adopted=int(i != a and f == a) if code else None)
    result = dict(main_observed=len(finals), gains=gains, losses=losses,
                  main_accuracy=sum(finals)/8 if len(finals)==8 else None,
                  change=(gains-losses)/8 if len(finals)==8 else None,
                  lower=sum(finals)/8 if assigned else None,
                  upper=(sum(finals)+8-len(finals))/8 if assigned else None,
                  transfer_accuracy=sum(transfers)/2 if len(transfers)==2 else None)
    for label, num, den in (("rair","b","bm"), ("underreliance","m","bm"),
                            ("rsr","c","chd"), ("harmful","h","chd"), ("other","d","chd"),
                            ("adoption","bhw","bmchdiewt")):
        hits = sum(c in num for c in categories)
        eligible = sum(c in den for c in categories)
        result[label+"_n"], result[label+"_d"] = hits, eligible
        result[label] = hits/eligible if eligible else None
    expect(s, **result)
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trials", type=Path)
    parser.add_argument("session", type=Path)
    args = parser.parse_args()
    print(audit(args.trials.read_bytes(), args.session.read_bytes()))
