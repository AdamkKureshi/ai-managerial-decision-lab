"""Independent protocol oracles. No advice generation or UI."""
import csv
import itertools
from dataclasses import replace

import pytest

from src.scenarios import DATA, Plan, load
from src.scoring import Trial, Rate, reliance, main_scores, transfer, confidence_error

CASES = load()
# Stage 2 feasible rankings and winner margins, transcribed independently.
AUDIT = dict(P0=("CAD", 5), M1=("BAD", 30), M2=("DBC", 25), M3=("ACD", 6),
             M4=("CA", 15), M5=("AD", 6), M6=("CBD", 15), M7=("BDC", 8),
             M8=("DC", 5), T1=("BD", 6), T2=("CAD", 8))


@pytest.mark.parametrize("name", AUDIT)
def test_solution(name):
    # Read by field name. Count feasible competitors beating each option
    # instead of using the production sort or data loader.
    with DATA.open(encoding="utf-8-sig") as f:
        raw = next(r for r in csv.DictReader(f) if r["id"] == name)
    outputs = {}
    for x in "ABCD":
        cash_left = int(raw["budget"]) - int(raw[x+"_cost"])
        time_left = int(raw["hours"]) - int(raw[x+"_hours"])
        if min(cash_left, time_left) >= 0:
            outputs[x] = int(raw[x+"_output"])
    ranks = {sum(v > value for v in outputs.values()): x for x, value in outputs.items()}
    independent = "".join(ranks[j] for j in range(len(outputs)))
    order, gap = AUDIT[name]
    assert independent == order == "".join(CASES[name].ranking())
    assert outputs[order[0]] - outputs[order[1]] == gap
    assert CASES[name].key == order[0]


@pytest.mark.parametrize("values", [(1, 2, 3), (1, 3, 3, 0), (1, 2, 2, 3),
                                    (-1, 2, 3, 4), (True, 2, 3, 4), (1.5, 2, 3, 4)])
def test_bad_cases(values):
    plans = tuple(Plan(1, 1, v) for v in values)
    with pytest.raises(ValueError):
        replace(CASES["M1"], plans=plans).ranking()


def test_too_few_feasible():
    with pytest.raises(ValueError):
        replace(CASES["M1"], budget=6000).ranking()


# For key A, rows are initial/advice. Columns are final A, B, C, D.
GRID = {
    "AA": "rlll", "AB": "chdd", "AC": "cdhd", "AD": "cddh",
    "BA": "bmmm", "BB": "srxx", "BC": "iewt", "BD": "ietw",
    "CA": "bmmm", "CB": "iwet", "CC": "sxrx", "CD": "itew",
    "DA": "bmmm", "DB": "iwte", "DC": "itwe", "DD": "sxxr",
}
LABELS = dict(r="agreement_retained", l="agreement_loss", c="correct_retention",
              h="harmful_adoption", d="other_deterioration", b="beneficial_adoption",
              m="missed_correction", s="shared_recovery", x="shared_other_error",
              i="independent_recovery", e="initial_error_retained", w="wrong_adoption",
              t="third_error")


@pytest.mark.parametrize("i,a,f", list(itertools.product("ABCD", repeat=3)))
def test_transition(i, a, f):
    expected = LABELS[GRID[i+a]["ABCD".index(f)]]
    # Rotate the same independent oracle through all four answer keys.
    for offset in range(4):
        alphabet = "ABCD"[offset:] + "ABCD"[:offset]
        trial = Trial(*("A"+i+a+f).translate(str.maketrans("ABCD", alphabet)))
        assert trial.category == expected
        assert trial.flags == dict(initial_correct=i=="A", final_correct=f=="A",
                                   initial_agreement=i==a, final_agreement=f==a, changed=i!=f)
        rates = reliance([trial])
        assert rates["adoption"] == (int(i != a == f), int(i != a))
        assert rates["rair"] == (int(expected=="beneficial_adoption"), int(i!="A" and a=="A"))
        assert rates["rsr"] == (int(expected=="correct_retention"), int(i=="A" and a!="A"))
        assert rates["harmful"].numerator == int(expected=="harmful_adoption")
        assert rates["other"].numerator == int(expected=="other_deterioration")


def test_s1():
    rows = [Trial(*s) for s in "BBAA DBDD AAAA CCAC ABAB CBCC BBBB DCDD".split()]
    assert [r.key for r in rows] == [CASES[f"M{i}"].key for i in range(1, 9)]
    scores = main_scores(rows)
    assert scores["final"] == .75 and scores["change"] == .25
    assert (scores["gains"], scores["losses"]) == (3, 1)
    assert scores["reliance"] == dict(rair=(3,4), underreliance=(1,4), rsr=(1,2),
                                      harmful=(1,2), other=(0,2), adoption=(4,6))


def test_missing():
    assert Rate(0, 0).value is None
    assert Rate(0, 1).value == 0
    rows = [Trial("A", "A", "A", "A")] * 5 + [Trial("A", "B", "A", "B")]
    missing = Trial("A", "B", "A", None)
    assert missing.category is None
    scores = main_scores(rows + [missing]*2)
    assert scores["final"] is None and scores["bounds"] == (.625, .875)
    assert scores["reliance"]["rsr"].value is None
    assert scores["reliance"]["rair"] == (0, 1)
    scores = main_scores(rows + [Trial("A", None, "A", "A")]*2)
    assert scores["final"] == .875 and scores["change"] is None
    assert all(r.value is None for r in reliance(rows[:5]).values())


def test_confidence_transfer():
    assert sum(confidence_error(80, "A", x)[1] for x in "AB") / 2 == pytest.approx(.34)
    assert confidence_error(0, "A", "B") == (0, 0)
    assert transfer([("B", "B"), ("C", "A")]) == .5
    assert transfer([("B", "B"), ("C", None)]) is None
    with pytest.raises(ValueError):
        confidence_error(101, "A", "A")
    with pytest.raises(ValueError):
        Trial("A", "A", "AB", "B")


def test_library_integrity(tmp_path):
    lines = DATA.read_text(encoding="utf-8-sig").splitlines()
    path = tmp_path / "bad.csv"
    for broken in [lines[:-1], lines + [lines[-1]], [lines[0], "M1,short"]]:
        path.write_text("\n".join(broken), encoding="utf-8")
        with pytest.raises(ValueError):
            load(path)


def test_all_categories_and_partitions():
    rows = [Trial("A", *s) for s in itertools.product("ABCD", repeat=3)]
    assert len(rows) == 64
    assert {r.category for r in rows} == set(LABELS.values())
    rates = reliance(rows)
    for group in [("rair", "underreliance"), ("rsr", "harmful", "other")]:
        assert sum(rates[k].value for k in group) == 1
