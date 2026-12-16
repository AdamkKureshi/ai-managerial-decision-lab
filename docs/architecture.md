# How a decision becomes a research record

The repository has two entry points. [app.py](../app.py) runs a local demonstration. [run_notebook.py](../run_notebook.py) replays the synthetic analysis in a fresh kernel. They share the scenario library and scoring rules. The notebook never reads downloaded demo records.

| Layer | Responsibility |
|---|---|
| [Scenarios](../src/scenarios.py) | Load 11 fictional cases and rank feasible options independently of the advice shown. |
| [Workflow](../src/workflow.py) | Accept one committed answer per step, preserve initial decisions and measure elapsed time. |
| [Assignment](../src/assignment.py) and [recommendations](../src/recommendations.py) | Select a schedule, pick the scheduled option and optionally add the factual reason. |
| [Scoring](../src/scoring.py) | Classify initial, advised and final choices against the key. |
| [Exports](../src/exports.py) and [audit](../src/audit.py) | Produce two in-memory CSVs and independently reconstruct scores before download. |
| [Simulation](../src/synthetic.py) and [analysis](../src/analysis.py) | Generate seeded records, verify provenance and scores, then aggregate synthetic sessions. |

### Worked trace

In M1, B is optimal at 150 additional cases. Suppose the first choice is B, the suggestion is A and the final choice is C. The decision worsens, yet the suggested plan was never chosen. This counts as other deterioration. With final choice A instead, it counts as harmful adoption. Both outcomes enter the denominator for correct retention.

### Data boundaries

Each stage uses the protocol's A–D option labels. The Streamlit session holds responses until cleared, disconnected or closed. Downloaded files are local to the user. A closed partial run may include future scheduled advice, but only revealed suggestions populate the displayed option. See the [data dictionary](data-dictionary.md) for missing values and field meanings.

The synthetic branch uses generated session identifiers and known stopping points. Its pre-aggregation audit checks paired records, assignment and derived scores. A simulation can reproduce a programmed behaviour without demonstrating that a person would behave that way.

## Data and scoring

[Scenario data](../data/scenarios_v1.csv) contains P0 practice, M1–M8 main and T1–T2 transfer. Each row gives a monthly budget in pounds, staff-hour limit and four plans with cost, hours and additional units completed. [The solver](../src/scenarios.py) ranks feasible plans by descending output using inclusive limits. The first two ranks must be unique. Option order is A through D.

[Scoring](../src/scoring.py) takes the verified key and observed initial, displayed advice and final letters in that order. Trial.category labels a complete transition. Missing fields use None. The caller supplies eight main slots to main_scores, including missing responses. Keep practice and transfer separate. Case identity, presentation validity and slot uniqueness must be checked by the future session layer. The scorer deliberately accepts any displayed letter for exhaustive verification.

RAIR counts corrections among initial errors receiving correct advice. RSR counts correct retentions among initially correct decisions receiving wrong advice. Switching to a third wrong option is a separate loss. Rate.value returns None for zero opportunities. Transfer takes two key/choice pairs. Confidence error returns signed probability error and its square for one observation.

## Recommendations and assignment

[Engine 1.0](../src/recommendations.py) takes an assigned slot, one-based main position and matching scenario. It displays the optimal feasible plan except at two scheduled positions, where it uses the feasible runner-up. R gives only the recommendation. E adds a true statement about that plan's feasibility and output. The deterministic rule has no initial-response input. It rejects practice, transfer and mismatched cases.

[Assignment](../src/assignment.py) implements eight cyclic orders crossed with R and E. For synthetic or functional runs, use a dedicated local SQLite file per experiment and opaque synthetic IDs. The example below runs in a temporary directory.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from src.assignment import Ledger
from src.recommendations import recommend
from src.scenarios import load

with TemporaryDirectory() as folder:
    ledger = Ledger(Path(folder) / "run.sqlite3")
    block = ledger.freeze(seed=42)
    method, seed, order = ledger.manifest(block)
    slot = ledger.assign("synthetic-01", practice_complete=True).slot
    advice = recommend(slot, 1, load()[slot.main[0]])
    print(advice.line, advice.reason)
```

Each freeze stores a new shuffled block before use. Omit the seed for a fresh 128-bit draw. The ledger rejects repeated seeds. Preserve the database for exact replay because shuffle implementations may vary. [Seed 42 example](../data/synthetic_manifest_42.csv) is a fixed verification fixture. Allocation consumes the next unused slot transactionally after practice. Reusing a session ID retrieves the same slot. Abandonment does not return it to the pool. Exhaustion requires another frozen block. Only local synthetic and functional use has been tested.

For independent demonstrations, demo_draw(state) uses a private session mapping and never touches the ledger. Preserve that mapping across rerenders. Exact balance applies only to complete blocks. Cyclic schedules do not balance every predecessor or error pair.
