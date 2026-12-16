from statistics import mean
import pytest

from src.synthetic import simulate
from src.analysis import frames, quality, reliance, calibration


@pytest.mark.parametrize("table,field,value", [
    (1, "main_accuracy", "1.25"), (0, "reference_option", "Z"),
    (0, "simulation_index", -1), (1, "arm", "unknown")])
def test_modified_handoff(table, field, value):
    pair = simulate(size=2, censor=False)
    pair[table][0][field] = value
    with pytest.raises(ValueError):
        frames(pair)


def test_replay_and_isolation():
    pair = simulate(size=16)
    assert pair == simulate(size=16)
    assert pair != simulate(seed=17, size=16)
    pair[0][0]["data_origin"] = "demo"
    with pytest.raises(ValueError):
        frames(pair)


def test_independent_synthetic_reconstruction():
    pair = simulate()
    t,s = frames(pair)
    q, r = quality(t,s), reliance(s)
    totals, bands, _ = calibration(t)
    for arm in ("E","R"):
        all_rows = [x for x in pair[0] if x["arm"]==arm and x["phase"]=="main"]
        obs = [x for x in all_rows if x["final_choice"]]
        complete = {x["session_id"] for x in obs}
        complete.difference_update(x["session_id"] for x in all_rows if not x["final_choice"])
        correct = lambda x: x["reference_option"] == x["final_choice"]
        final = mean(correct(x) for x in obs if x["session_id"] in complete)
        assert q.at[arm,"final"] == pytest.approx(final)
        assert q.at[arm,"lower"] == pytest.approx(sum(map(correct,obs))/len(all_rows))
        assert q.at[arm,"upper"] == pytest.approx(1-sum(not correct(x) for x in obs)/len(all_rows))
        for label in ("rair","rsr"):
            eligible = [x for x in obs if x["initial_choice"] != x["displayed_option"]
                        and x["reference_option"] == x["displayed_option" if label=="rair" else "initial_choice"]]
            row = r.loc[(arm,label)]
            assert row.opportunities == len(eligible)
            assert row.hits == sum(map(correct, eligible))
            ids = {x["session_id"] for x in eligible}
            assert row.equal_session == pytest.approx(mean(
                mean(correct(x) for x in eligible if x["session_id"]==sid) for sid in ids))
        for stage in ("initial","final"):
            errors = [int(x[stage+"_confidence"])-100*(x[stage+"_choice"]==x["reference_option"])
                      for x in obs]
            assert totals.at[(arm,stage),"bias"] == pytest.approx(mean(errors)/100)
            assert totals.at[(arm,stage),"brier"] == pytest.approx(mean(e*e for e in errors)/10000)
            assert bands.loc[(arm,stage),"count"].sum() == len(obs)


def test_calibration_boundaries():
    t,_ = frames(simulate(size=2,censor=False))
    rows = t[t.phase=="main"].iloc[:8].copy()
    rows["initial_confidence"] = [0,49,50,69,70,89,90,100]
    rows["final_confidence"] = 80
    rows["final_correct"] = [1,0]*4
    totals,bands,_ = calibration(rows)
    arm = rows.arm.iloc[0]
    assert list(bands.loc[(arm,"initial"),"count"]) == [2]*4
    assert list(bands.loc[(arm,"final"),"count"]) == [0,0,8,0]
    assert totals.at[(arm,"final"),"brier"] == pytest.approx(.34)


def test_no_opportunities():
    _,s = frames(simulate(size=16))
    s = s[s.rsr_d==0]
    assert len(s) and reliance(s).xs("rsr",level=1).pooled.isna().all()
