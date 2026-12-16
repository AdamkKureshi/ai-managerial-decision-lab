from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from src.scenarios import load
from src.workflow import Demo

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def click(app, index=0):
    app.button[index].click().run()
    assert not app.exception


def choose(app, option, confidence):
    app.radio[0].set_value(option)
    app.text_input[0].set_value(str(confidence))
    click(app)


@pytest.mark.parametrize("draw", [0, 9])
def test_complete_demo(monkeypatch, draw):
    monkeypatch.setattr("src.assignment.randbelow", lambda n: draw)
    app = AppTest.from_file(APP, default_timeout=10).run()
    click(app)
    demo = app.session_state["demo"]
    assert not demo.draw
    click(app)
    assert app.error and not demo.responses
    for value in ("-1", "101", "50.1", "a"):
        choose(app, "A", value)
        assert app.error and not demo.responses
    choose(app, "B", 0)
    assert not demo.draw and not demo.advice
    choose(app, "C", 100)
    slot = demo.slot
    cases = load()
    for j, name in enumerate(slot.main, 1):
        assert demo.current == (name, "initial")
        assert not app.info and name not in demo.advice
        assert app.radio[0].value is None and app.text_input[0].value == ""
        table = [m.value for m in app.markdown if "| Plan |" in m.value]
        assert len(table) == 1
        choose(app, "B", 64)
        locked = demo.responses[name, "initial"]
        assert (locked.choice, locked.confidence) == ("B", 64)
        assert demo.current == (name, "final")
        assert app.radio[0].value is None and app.text_input[0].value == ""
        assert table == [m.value for m in app.markdown if "| Plan |" in m.value]
        assert len(app.info) == 1 and app.info[0].value.startswith("Recommended plan")
        assert ("meets both limits" in app.info[0].value) == (slot.arm == "E")
        assert (demo.advice[name].option != cases[name].key) == (j in slot.errors)
        assert not demo.submit(demo.step-1, "A", 90, cases)
        start = demo.started
        app.run()
        assert demo.slot == slot and demo.started == start
        assert demo.responses[name, "initial"] == locked
        choose(app, cases[name].key, 95)
        assert demo.responses[name, "initial"] == locked
    for name in slot.transfer:
        assert demo.current == (name, "transfer")
        assert not app.info and not app.expander
        assert not any("Locked choice" in m.value for m in app.markdown)
        assert app.radio[0].value is None and app.text_input[0].value == ""
        choose(app, cases[name].key, 75)
    assert len(demo.responses) == 20 and len(demo.advice) == 8
    assert len(app.radio) == 2 and not app.expander
    click(app)
    assert app.error and not demo.checks
    app.radio[0].set_value("Unsure")
    app.radio[1].set_value("Unsure")
    click(app)
    assert len(app.expander) == 11
    assert len(app.get("download_button")) == 2
    assert [x.value for x in app.subheader if "optimal" in x.value] == [
        "Main decisions · 8 of 8 optimal", "Independent decisions · 2 of 2 optimal"]
    click(app)
    assert app.session_state["demo"] == Demo()


def test_discard():
    app = AppTest.from_file(APP).run()
    click(app)
    choose(app, "A", 50)
    click(app, 1)
    assert app.session_state["demo"] == Demo(step=-1)
    click(app)
    assert app.session_state["demo"] == Demo()


def test_end_for_partial_download():
    app = AppTest.from_file(APP, default_timeout=10).run()
    click(app)
    assert not app.get("download_button")
    choose(app, "B", 50)
    choose(app, "C", 75)
    choose(app, "A", 0)
    assert not app.get("download_button")
    click(app, 2)
    assert not app.radio and len(app.get("download_button")) == 2
    demo = app.session_state["demo"]
    assert demo.step == -2 and demo.ended_at == 4
    app.run()
    assert len(app.get("download_button")) == 2
    click(app)
    assert not app.get("download_button")
