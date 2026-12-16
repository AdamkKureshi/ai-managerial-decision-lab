"""Exercise each scheduled slot through the demo, CSV and independent audit."""
import pytest

from src.analysis import frames
from src.assignment import SLOTS
from src.audit import audit, read
from src.exports import export_session
from src.scenarios import load
from src.workflow import Demo


@pytest.mark.parametrize("draw", range(16))
def test_always_follow_after_correct_initial(monkeypatch, draw):
    # Deliberately follow even harmful suggestions. Transfer remains unaided.
    monkeypatch.setattr("src.assignment.randbelow", lambda n: draw)
    demo = Demo(step=1)
    cases = load()
    for step in range(1, 21):
        name, phase = demo.current
        choice = cases[name].key
        if phase == "final" and name != "P0":
            choice = demo.advice[name].option
        else:
            assert name not in demo.advice
        demo.start_timer()
        assert demo.submit(step, choice, 80, cases)
    assert demo.step == 21 and demo.slot == SLOTS[draw]
    demo.checks = ("Yes" if demo.slot.arm == "E" else "No", "Highest feasible output")
    demo.step = 22
    pair = export_session(demo, "functional_test")
    outcomes = audit(*pair)
    assert outcomes["main_accuracy"] == .75
    assert outcomes["change"] == -.25
    assert outcomes["harmful_n"] == outcomes["harmful_d"] == 2
    assert outcomes["rsr"] == 0 and outcomes["rair"] is None
    assert outcomes["transfer_accuracy"] == 1
    with pytest.raises(ValueError, match="Synthetic"):
        frames(tuple(map(read, pair)))
