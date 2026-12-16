"""Deterministic advice for the eight main cases only."""
from dataclasses import dataclass

from .assignment import Slot
from .scenarios import OPTIONS, Scenario

ENGINE_VERSION = "1.0"


@dataclass(frozen=True)
class Advice:
    option: str
    reason: str | None

    @property
    def line(self):
        return f"Recommended plan {self.option}."


def recommend(slot: Slot, position: int, case: Scenario) -> Advice:
    """One-based main position. Caller controls reveal after initial lock."""
    if type(position) is not int or not 1 <= position <= 8:
        raise ValueError("Expected main position 1..8")
    if case.id != slot.main[position - 1]:
        raise ValueError("Case does not match assigned main position")
    rank = 1 if position in slot.errors else 0
    option = case.ranking()[rank]
    plan = case.plans[OPTIONS.index(option)]
    reason = None
    if slot.arm == "E":
        # Case labels end in a verb such as 'processed' or 'completed'.
        unit = case.unit.rsplit(" ", 1)[0]
        reason = (f"Plan {option} meets both limits and completes "
                  f"{plan.output} additional {unit} this month.")
    return Advice(option, reason)
