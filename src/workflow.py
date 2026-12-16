"""Session-only demo. Each accepted step advances once."""
from dataclasses import dataclass, field
from time import monotonic
from uuid import uuid4
from .assignment import demo_draw
from .recommendations import recommend
from .scenarios import OPTIONS

REASONS = ("Yes", "No", "Unsure")
OBJECTIVES = ("Highest feasible output", "Lowest cost", "Fewest hours",
              "Highest output regardless of limits", "Unsure")


@dataclass(frozen=True)
class Response:
    choice: str
    confidence: int
    elapsed_ms: int | None


@dataclass
class Demo:
    step: int = 0
    session_id: str = field(default_factory=lambda: uuid4().hex, compare=False)
    ended_at: int | None = None
    draw: dict = field(default_factory=dict)
    responses: dict = field(default_factory=dict)
    advice: dict = field(default_factory=dict)
    checks: tuple = ()
    started: float | None = None

    @property
    def slot(self):
        if not self.draw:
            raise ValueError("Practice incomplete")
        return demo_draw(self.draw)

    @property
    def current(self):
        if self.step in (1, 2):
            return "P0", "initial" if self.step == 1 else "final"
        if 3 <= self.step <= 18:
            return self.slot.main[(self.step-3)//2], "initial" if self.step % 2 else "final"
        if self.step in (19, 20):
            return self.slot.transfer[self.step-19], "transfer"
        raise ValueError("No active decision")

    def start_timer(self):
        if self.started is None:
            self.started = monotonic()

    def submit(self, step, choice, confidence, cases):
        if step != self.step or self.started is None:
            return False
        name, phase = self.current
        if choice not in tuple(OPTIONS) or type(confidence) is not int or not 0 <= confidence <= 100:
            raise ValueError("Choose a plan and enter a whole percentage from 0 to 100.")
        response = Response(choice, confidence, round((monotonic()-self.started)*1000))
        self.responses[name, phase] = response
        if step == 2:
            demo_draw(self.draw)
        if phase == "initial" and name != "P0":
            self.advice[name] = recommend(self.slot, (step-3)//2+1, cases[name])
        self.step += 1
        self.started = None
        return True
