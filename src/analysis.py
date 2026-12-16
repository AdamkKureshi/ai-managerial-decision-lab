"""Descriptive summaries of a single audited synthetic run."""
import pandas as pd
from .audit import audit
from .exports import encode

RATES = ("rair", "underreliance", "rsr", "harmful", "other", "adoption")


def frames(pair):
    trials, sessions = (pd.DataFrame(rows) for rows in pair)
    for df in (trials, sessions):
        if set(df.data_origin) != {"synthetic"}:
            raise ValueError("Synthetic data only")
    context = ["model","seed","censored"]
    if any(set(context + ["simulation_index"]) - set(df) for df in (trials,sessions)):
        raise ValueError("Missing simulation provenance")
    if len(pd.concat([trials[context],sessions[context]]).drop_duplicates()) != 1:
        raise ValueError("Mixed simulation runs")
    if (sessions.session_id.duplicated().any() or trials.trial_id.duplicated().any()
            or set(trials.session_id) != set(sessions.session_id)
            or not trials.groupby("session_id").size().eq(11).all()):
        raise ValueError("Unpaired or duplicate records")
    if sessions.simulation_index.duplicated().any():
        raise ValueError("Duplicate simulation index")
    # Recheck raw handoffs before pandas converts empty fields to NaN.
    groups = {}
    for row in pair[0]:
        groups.setdefault(row["session_id"], []).append(row)
    for summary in pair[1]:
        rows = groups[summary["session_id"]]
        if any(r["simulation_index"] != summary["simulation_index"] for r in rows):
            raise ValueError("Inconsistent simulation index")
        audit(encode(rows), encode([summary]))
    columns = ["main_observed","main_accuracy","lower","upper","gains","losses",
               "change","transfer_accuracy"]
    for key in RATES:
        columns += [key, key+"_n", key+"_d"]
    for col in columns:
        sessions[col] = pd.to_numeric(sessions[col])
    for col in ("initial_correct","final_correct","initial_confidence","final_confidence",
                "initial_ms","final_ms","advice_correct","adopted"):
        trials[col] = pd.to_numeric(trials[col])
    return trials, sessions


def quality(t, s):
    rows = []
    for arm, group in s.groupby("arm"):
        full = group.dropna(subset=["main_accuracy"])
        main = t[(t.phase=="main") & t.session_id.isin(full.session_id)]
        rows.append(dict(arm=arm, assigned=len(group), started=(group.step.astype(int)>3).sum(),
                         main_complete=len(full), ended_early=(group.session_status=="ended_early").sum(),
                         initial=main.initial_correct.mean(), final=full.main_accuracy.mean(),
                         change=full.change.mean(), gains=full.gains.sum(), losses=full.losses.sum(),
                         gain_per_slot=full.gains.mean()/8, harm_per_slot=full.harmful_n.mean()/8,
                         correct_advice=main.loc[main.advice_correct==1,"final_correct"].mean(),
                         wrong_advice=main.loc[main.advice_correct==0,"final_correct"].mean(),
                         lower=group.lower.mean(), upper=group.upper.mean(),
                         transfer_n=group.transfer_accuracy.count(),
                         transfer=group.transfer_accuracy.mean()))
    return pd.DataFrame(rows).set_index("arm")


def reliance(s):
    rows = []
    for arm, group in s.groupby("arm"):
        for key in RATES:
            n, d = group[key+"_n"], group[key+"_d"]
            full = group.main_observed.eq(8)
            rows.append(dict(arm=arm, outcome=key, hits=n.sum(), opportunities=d.sum(),
                             eligible_sessions=d.gt(0).sum(), zero_complete=(d.eq(0)&full).sum(),
                             partial=(~full).sum(), zero_partial=(d.eq(0)&~full).sum(),
                             pooled=n.sum()/d.sum() if d.sum() else float("nan"),
                             equal_session=group[key].mean(),
                             completers=n[full].sum()/d[full].sum() if d[full].sum() else float("nan")))
    return pd.DataFrame(rows).set_index(["arm","outcome"])


def calibration(t):
    main = t[t.phase=="main"].dropna(subset=["initial_correct","final_correct",
                                              "initial_confidence","final_confidence"])
    parts = []
    for stage in ("initial","final"):
        p = main[stage+"_confidence"]/100
        y = main[stage+"_correct"]
        parts.append(pd.DataFrame(dict(arm=main.arm, stage=stage, confidence=p,
                                       accuracy=y, bias=p-y, brier=(p-y)**2,
                                       ms=main[stage+"_ms"])))
    paired = pd.concat(parts, ignore_index=True)
    paired["band"] = pd.cut(paired.confidence, [0,.5,.7,.9,1.01], right=False,
                            labels=["0–49","50–69","70–89","90–100"])
    by = ["arm","stage"]
    totals = paired.groupby(by)[["confidence","accuracy","bias","brier"]].mean()
    timing = paired.groupby(by).ms.quantile([.25,.5,.75]).unstack()
    bands = paired.groupby(by+["band"], observed=False).agg(
        count=("accuracy","size"), confidence=("confidence","mean"), accuracy=("accuracy","mean"))
    return totals, bands, timing
