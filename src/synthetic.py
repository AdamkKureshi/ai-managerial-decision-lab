"""Seeded software fixtures. No participant data or fitted parameters."""
from random import Random
from uuid import NAMESPACE_URL, uuid5

from .assignment import SLOTS
from .audit import audit, read
from .exports import export_session
from .recommendations import recommend
from .scenarios import load
from .workflow import Demo, Response

SEED = 73126
N = 128
# Switch probability given disagreement, by correct/incorrect suggestion.
RULES = {"neutral": (.55, .55), "persuasion": (.80, .80), "selective": (.80, .25)}


def simulate(model="persuasion", *, seed=SEED, size=N, censor=True):
    """Generate audited Stage 6 rows. Matched streams isolate model changes."""
    if model not in RULES or size < 1:
        raise ValueError("Specify a known model and positive size")
    cases = load()
    trials, sessions = [], []
    for index in range(size):
        rng = Random(f"p03-v1/{seed}/{index}")
        draw = rng.randrange(16)
        slot = SLOTS[draw]
        identity = f"p03/{seed}/{index}/{model}/{censor}"
        demo = Demo(session_id=uuid5(NAMESPACE_URL, identity).hex,
                    draw={"p03_demo_v1": draw})
        stop = rng.choice([6, 11, 16, 19, 20, 21] + [22]*26)
        if not censor:
            stop = 22
        demo.step = 22 if stop == 22 else -2
        if stop < 22:
            demo.ended_at = stop
        else:
            demo.checks = ("Yes" if slot.arm == "E" else "No", "Highest feasible output")
        skill = rng.uniform(.35, .85)
        rates = RULES[model if slot.arm == "E" else "neutral"]
        for j, name in enumerate(("P0", *slot.main, *slot.transfer)):
            case = cases[name]
            start = 2*j+1 if j <= 8 else j+10
            if start >= stop:
                break
            wrong = rng.choice([x for x in "ABCD" if x != case.key])
            initial = case.key if rng.random() < skill else wrong
            confidence = rng.randint(35, 95)
            stage = "initial" if j <= 8 else "transfer"
            demo.responses[name, stage] = Response(initial, confidence, rng.randint(3000, 28000))
            final = initial
            if 1 <= j <= 8:
                advice = recommend(slot, j, case)
                demo.advice[name] = advice
                if rng.random() < rates[int(advice.option != case.key)]:
                    final = advice.option
            if j <= 8 and start+1 < stop:
                demo.responses[name, "final"] = Response(
                    final, min(100, confidence+8), rng.randint(1500, 13000))
        pair = export_session(demo, origin="synthetic")
        audit(*pair)
        context = dict(model=model, seed=seed, censored=censor, simulation_index=index)
        trials.extend(dict(r, **context) for r in read(pair[0]))
        sessions.append(dict(read(pair[1])[0], **context))
    return trials, sessions
