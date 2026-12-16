import pytest
from src.audit import audit, read
from src.exports import encode, export_session
from src.workflow import Demo, Response
from src.scenarios import load
from src.recommendations import recommend

CASES = load()


def fixture(step=22, draw=0):
    demo = Demo(step=22 if step == 22 else -2, ended_at=None if step == 22 else step)
    if step == 22:
        demo.checks = ("Unsure", "Unsure")
    names = ["P0"]
    if step >= 3:
        demo.draw["p03_demo_v1"] = draw
        names += [*demo.slot.main, *demo.slot.transfer]
    # S1 choices from the approved hand-scored verification session.
    pairs = ["BC","BA","BD","AA","CC","BB","BC","BB","CD","B","A"]
    cursor = 1
    for j, name in enumerate(names):
        stages = ("initial","final") if j <= 8 else ("transfer",)
        for phase, letter in zip(stages, pairs[j]):
            if cursor < step:
                demo.responses[name, phase] = Response(letter, 0 if cursor % 2 else 100, 0)
                if phase == "initial" and j:
                    demo.advice[name] = recommend(demo.slot, j, CASES[name])
            cursor += 1
    return demo


@pytest.mark.parametrize("draw", range(16))
def test_all_boundaries(draw):
    for step in range(1,23):
        demo = fixture(step, draw)
        pair = export_session(demo, "functional_test")
        assert pair == export_session(demo, "functional_test")
        scores = audit(*pair)
        assert scores["main_observed"] == max(0,min(8,(step-3)//2))
        assert (scores["main_accuracy"] is None) == (step < 19)
        assert (scores["transfer_accuracy"] is None) == (step < 21)


def test_hand_example():
    pair = export_session(fixture(), "synthetic")
    scores = audit(*pair)
    assert scores["main_accuracy"] == .75 and scores["change"] == .25
    assert scores["rair"] == .75 and scores["rsr"] == scores["harmful"] == .5
    assert scores["adoption"] == 4/6 and scores["transfer_accuracy"] == .5


def test_missing():
    demo = fixture(4)
    demo.responses["M1","initial"] = Response("B",0,None)
    pair = export_session(demo)
    rows = read(pair[0])
    assert rows[1]["initial_confidence"] == "0" and rows[1]["initial_ms"] == ""
    assert rows[1]["timing_missing"] == "1" and rows[1]["final_correct"] == ""
    assert rows[1]["displayed_option"] == "A" and rows[1]["category"] == ""
    assert rows[2]["scheduled_option"] and not rows[2]["displayed_option"]
    scores = audit(*pair)
    assert scores["rsr"] is None and scores["rsr_d"] == 0
    assert (scores["lower"],scores["upper"]) == (0,1)


@pytest.mark.parametrize("field,value", [("data_origin","demo"),("scenario_id","M5"),
    ("case_sha256","bad"),("initial_confidence","101"),("displayed_option","D"),
    ("reference_option","A"),("category","bad"),("final_correct","1"),("initial_ms","-1")])
def test_corruption(field,value):
    trials, summary = export_session(fixture(), "synthetic")
    rows = read(trials)
    rows[1][field] = value
    with pytest.raises(ValueError):
        audit(encode(rows), summary)


def test_invalid_pairs_and_history():
    demo = fixture()
    trials, summary = export_session(demo)
    rows = read(trials)
    for invalid in [rows[:-1], rows+[rows[0]], [rows[0],rows[0],*rows[2:]]]:
        with pytest.raises(ValueError):
            audit(encode(invalid), summary)
    for invalid in [export_session(fixture())[1], summary.replace(b"0.75",b"0.25")]:
        with pytest.raises(ValueError):
            audit(trials, invalid)
    with pytest.raises(ValueError):
        export_session(demo, "human_study")
    with pytest.raises(ValueError):
        export_session(Demo(step=3))
    demo.responses.pop(("M1","initial"))
    with pytest.raises(ValueError):
        export_session(demo)
