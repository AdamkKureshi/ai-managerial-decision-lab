from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import sqlite3
import csv
from pathlib import Path
from contextlib import closing

import pytest

from src.assignment import Ledger, METHOD, SLOTS, Slot, demo_draw, shuffle
from src.recommendations import recommend
from src.scenarios import load

CASES = load()
# Protocol table, independent of the rotation formulas.
SCHEDULES = [
    ("12345678", (1, 4), "14", "12"),
    ("23456781", (2, 5), "36", "21"),
    ("34567812", (3, 6), "58", "12"),
    ("45678123", (4, 7), "72", "21"),
    ("56781234", (5, 8), "14", "21"),
    ("67812345", (6, 1), "36", "12"),
    ("78123456", (7, 2), "58", "21"),
    ("81234567", (8, 3), "72", "12"),
]
# Key and feasible runner-up, with audited outputs and display nouns.
EXPECTED = [
    ("BA", 150, 120, "service cases"), ("DB", 190, 165, "orders"),
    ("AC", 96, 90, "permits"), ("CA", 240, 225, "support tickets"),
    ("AD", 74, 68, "inspections"), ("CB", 315, 300, "invoices"),
    ("BD", 140, 132, "enquiries"), ("DC", 175, 170, "deliveries"),
]


@pytest.mark.parametrize("n", range(1, 9))
def test_paired_recommendations(n):
    order, positions, errors, transfer = SCHEDULES[n-1]
    r, e = Slot("R", n), Slot("E", n)
    assert r.main == e.main == tuple("M"+x for x in order)
    assert r.errors == e.errors == positions
    assert r.transfer == e.transfer == tuple("T"+x for x in transfer)
    for j, x in enumerate(order, 1):
        case = CASES["M"+x]
        plain, explained = (recommend(s, j, case) for s in (r, e))
        assert explained == recommend(e, j, case)
        letters, best, second, unit = EXPECTED[int(x)-1]
        letter = letters[int(x in errors)]
        output = second if x in errors else best
        assert plain.option == explained.option == letter
        assert plain.line == explained.line == f"Recommended plan {letter}."
        assert plain.reason is None
        assert explained.reason == (f"Plan {letter} meets both limits and completes "
                                    f"{output} additional {unit} this month.")
        plan = case.plans["ABCD".index(letter)]
        assert plan.cost <= case.budget and plan.hours <= case.hours and plan.output == output


@pytest.mark.parametrize("arm", ["R", "E"])
def test_observed_balance(arm):
    slots = [s for s in shuffle(47) if s.arm == arm]
    assert Counter(s.transfer for s in slots) == {("T1","T2"):4, ("T2","T1"):4}
    cells, errors, positions = Counter(), Counter(), Counter()
    for slot in slots:
        count = 0
        for j, name in enumerate(slot.main, 1):
            cells[name, j] += 1
            case = CASES[name]
            if recommend(slot, j, case).option != case.key:
                errors[name] += 1
                positions[j] += 1
                count += 1
        assert count == 2
    assert len(cells) == 64 and set(cells.values()) == {1}
    assert errors == {f"M{i}":2 for i in range(1,9)}
    assert positions == {i:2 for i in range(1,9)}


def test_reject_invalid_requests():
    for name in ("P0", "T1", "T2", "M2"):
        with pytest.raises(ValueError):
            recommend(Slot("R", 1), 1, CASES[name])
    for pos in (0, 9, True, 1.5):
        with pytest.raises(ValueError):
            recommend(Slot("E", 1), pos, CASES["M1"])
    for pair in [("X",1), ("E",0), ("R",9)]:
        with pytest.raises(ValueError):
            Slot(*pair)


def test_replay_and_abandonment(tmp_path, monkeypatch):
    path = tmp_path / "run.sqlite3"
    ledger = Ledger(path)
    block = ledger.freeze(42)
    order = shuffle(42)
    assert set(order) == set(SLOTS) and len(order) == 16
    assert order != shuffle(43)
    with pytest.raises(sqlite3.IntegrityError):
        ledger.freeze(42)
    with pytest.raises(ValueError):
        ledger.assign("early", practice_complete=False)
    for i, slot in enumerate(order, 1):
        record = ledger.assign(str(i), practice_complete=True)
        assert (record.block, record.position, record.slot) == (block, i, slot)
        assert Ledger(path).assign(str(i), practice_complete=True) == record
    with pytest.raises(LookupError):
        ledger.assign("17", practice_complete=True)
    next_block = ledger.freeze(43)
    assert ledger.assign("17", practice_complete=True).block == next_block
    assert ledger.assign("1", practice_complete=True).block == block
    monkeypatch.setattr("src.assignment.shuffle", lambda seed: ())
    assert Ledger(path).manifest(block) == (METHOD, 42, order)


def test_concurrent_duplicate_sessions(tmp_path):
    ledger = Ledger(tmp_path / "run.sqlite3")
    ledger.freeze()
    def allocate(n):
        return ledger.assign(str(n), practice_complete=True)
    with ThreadPoolExecutor(max_workers=4) as workers:
        results = list(workers.map(allocate, list(range(16))*2))
    assert results[:16] == results[16:]
    assert {r.position for r in results} == set(range(1,17))


def test_demo_isolated(monkeypatch):
    draws = iter(range(16))
    monkeypatch.setattr("src.assignment.randbelow", lambda size: next(draws))
    for expected in SLOTS:
        state = {}
        assert demo_draw(state) == demo_draw(state) == expected


def test_frozen_example(tmp_path):
    path = Path(__file__).parents[1] / "data" / "synthetic_manifest_42.csv"
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    db = Ledger(tmp_path / "example.sqlite3")
    block = db.freeze(42)
    method, seed, order = db.manifest(block)
    assert rows == [dict(method=method, seed=str(seed), position=str(i),
                         arm=s.arm, schedule=str(s.schedule))
                    for i, s in enumerate(order, 1)]


@pytest.mark.parametrize("damage", ["UPDATE blocks SET method='unknown'",
                                    "DELETE FROM slots WHERE position=16"])
def test_bad_manifest_rolls_back(tmp_path, damage):
    ledger = Ledger(tmp_path / "example.sqlite3")
    ledger.freeze(42)
    with closing(sqlite3.connect(ledger.path)) as db, db:
        db.execute(damage)
    with pytest.raises(ValueError):
        ledger.assign("test", practice_complete=True)
    with closing(sqlite3.connect(ledger.path)) as db:
        assert db.execute("SELECT COUNT(session) FROM slots").fetchone()[0] == 0
