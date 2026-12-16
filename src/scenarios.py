"""Protocol 1.0. Solve independently of advice and response data."""
import csv
from dataclasses import dataclass
from pathlib import Path

OPTIONS = "ABCD"
IDS = ("P0", *(f"M{i}" for i in range(1, 9)), "T1", "T2")
DATA = Path(__file__).resolve().parents[1] / "data" / "scenarios_v1.csv"


@dataclass(frozen=True)
class Plan:
    cost: int
    hours: int
    output: int


@dataclass(frozen=True)
class Scenario:
    id: str
    unit: str
    budget: int
    hours: int
    plans: tuple[Plan, ...]

    def ranking(self) -> tuple[str, ...]:
        if len(self.plans) != 4 or not self.unit.strip() or self.id not in IDS:
            raise ValueError("Invalid scenario identity or option count")
        values = [self.budget, self.hours]
        for p in self.plans:
            values.extend((p.cost, p.hours, p.output))
        if any(type(v) is not int or v < 0 for v in values):
            raise ValueError("Expected nonnegative integers")
        feasible = {label: p.output for label, p in zip(OPTIONS, self.plans)
                    if p.cost <= self.budget and p.hours <= self.hours}
        order = sorted(feasible, key=feasible.get, reverse=True)
        if len(order) < 2 or any(list(feasible.values()).count(feasible[x]) != 1
                                 for x in order[:2]):
            raise ValueError(f"{self.id} needs a unique winner and runner-up")
        return tuple(order)

    @property
    def key(self):
        return self.ranking()[0]


def load(path=DATA) -> dict[str, Scenario]:
    cases = {}
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = csv.reader(file)
        fields = [f"{x}_{v}" for x in OPTIONS for v in ("cost", "hours", "output")]
        if next(rows, None) != ["id", "unit", "budget", "hours", *fields]:
            raise ValueError("Unexpected columns")
        for row in rows:
            if len(row) != 16 or row[0] in cases:
                raise ValueError("Malformed or duplicate case")
            name, unit, budget, hours, *numbers = row
            plans = tuple(Plan(*map(int, numbers[i:i+3])) for i in range(0, 12, 3))
            case = Scenario(name, unit, int(budget), int(hours), plans)
            case.ranking()
            cases[name] = case
    if set(cases) != set(IDS):
        raise ValueError("Incomplete scenario library")
    return cases
