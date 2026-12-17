# AI-Assisted Managerial Decision-Making Lab

**Can managers make more correct decisions while becoming less likely to spot bad advice?**

A manager has £10,000 and 40 staff hours. One plan would close 180 additional cases but needs 48 hours. Two feasible plans would close 150 and 120. If an adviser recommends the 120-case plan and truthfully explains that it meets both limits, will the manager notice the better option?

This Python and Streamlit research prototype separates the manager's initial choice from the decision after advice. A deterministic rule controls which suggestion appears. No external AI service, API key or participant dataset is required.

[Research foundations](research/foundations.md) · [Experimental protocol](research/protocol.md) · [Executed notebook](notebooks/01_synthetic_experiment_analysis.ipynb) · [Verification report](docs/stage-8-audit.md)

> **Evidence status** — Local prototype verified with automated tests and scripted browser sessions. All analytical examples are synthetic. No human study, usability evaluation or empirical validation has been conducted. No hosted demo is available in this release candidate.

## Try the experiment

From the repository root, create a Python 3.13 environment. On Windows PowerShell, run

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

On macOS or Linux, use `python3.13 -m venv .venv` and substitute `.venv/bin/python` for the Windows interpreter path. Local verification used Windows and Python 3.13.2.

1. Practise choosing one plan within both limits. Rate the probability that your answer is correct from 0 to 100%.
2. Complete eight decisions. Each initial choice locks before the adviser appears. Choose again, even if you keep your first answer.
3. Try two unfamiliar cases independently, answer the closing questions and review the solutions.
4. Download the **Trials CSV** and **Session CSV** before clearing the session. To save an incomplete run, choose **End demo to download partial CSVs**. Discarding or losing the browser session can erase progress.

![A locked initial answer followed by a factual recommendation in the explanation condition](docs/verification/reveal.png)

[View the unaided transfer screen](docs/verification/transfer.png) · [View the narrow-screen example](docs/verification/narrow.png)

## What the experiment measures

Each session receives the recommendation alone (R) or the same recommendation with a factual justification (E). The adviser suggests the best feasible plan six times and the second-best feasible plan twice. The reason gives accurate information about the suggested plan even when a better plan exists.

| Question | Measure |
|---|---|
| Which group makes more correct final decisions? | Difference in mean final accuracy across complete eight-case sessions, E minus R in percentage points |
| When the initial choice was wrong and advice was correct, how often did the decision improve? | Relative AI reliance (RAIR) |
| When the initial choice was right and advice was wrong, how often did it survive? | Relative self-reliance (RSR) |
| Did a person abandon a correct choice for the wrong suggestion or another wrong option? | Harmful adoption and other deterioration, scored separately |
| How closely does confidence correspond to accuracy? | Signed bias, Brier score and confidence bands |
| Can the same decision rule be applied immediately without help? | Exploratory accuracy on two new cases |

Agreement can predate advice. For example, choosing B twice when the adviser also suggests B gives no observable switch. A session with no eligible switches has an undefined conditional rate. The [measurement rules](docs/data-dictionary.md) preserve both numerator and denominator.

## A worked synthetic example

The [analysis notebook](notebooks/01_synthetic_experiment_analysis.ipynb) generates 128 fictional sessions per run. In one scenario, the simulator makes E more likely to follow **both** correct and incorrect suggestions. Since three quarters of suggestions are correct, final accuracy can rise even as more correct initial decisions are lost to bad advice.

![Synthetic comparison. Final accuracy is 64.9% in R and 74.4% in E. Correct retention falls from 29.7% to 22.5%.](docs/synthetic-reliance.png)

These percentages reflect a programmed rule and a particular random draw. The notebook also compares neutral and selective advice taking, alternative weighting, incomplete sessions and missing-outcome bounds. It does not estimate the effect of explanations on real managers.

## Reproduce the checks

Use the same environment from the demo instructions. The developer dependencies include the analysis packages.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q -W error
.\.venv\Scripts\python.exe -m src.audit data/synthetic_s1_trials.csv data/synthetic_s1_session.csv
.\.venv\Scripts\python.exe run_notebook.py --check
```

The independent checker reads [trial rows](data/synthetic_s1_trials.csv) and their [session summary](data/synthetic_s1_session.csv). The hand-scored example should return 6/8 final accuracy, 3/4 RAIR and 1/2 RSR. Replace those paths with a matching downloaded pair to check a demo. Demo records are excluded from the synthetic notebook.

The notebook check compares saved outputs without rewriting them. Running `run_notebook.py` without the flag regenerates the notebook. Exact figure bytes can vary across rendering environments. See the [audit](docs/stage-8-audit.md) for browser checks and the [architecture guide](docs/architecture.md) for the separate balanced allocator.

## Research scope and limitations

The design draws on judge–advisor research, work on [explanation and acceptance](https://www.microsoft.com/en-us/research/publication/does-the-whole-exceed-its-parts-the-effect-of-ai-explanations-on-complementary-team-performance/) and [appropriate reliance](https://arxiv.org/abs/2302.02187). Its contribution is a reproducible implementation of these distinctions in fictional managerial decisions.

Both groups receive advice. The contrast concerns the additional factual reason, including its reading demands. Two incorrect suggestions create few opportunities to measure self-reliance. Immediate transfer cannot establish retention. The public-facing workflow uses independent demo draws, so group balance is not guaranteed. The local demo keeps responses in session memory and has no participant database.

Future work could pilot the cases, add an unaided reconsideration group and assess delayed transfer. Human research would require its own ethics, consent, privacy and sample-size arrangements.

## Contributions and AI assistance

The portfolio owner selected the research direction, approved the experimental design and measurement choices, and reviewed the staged development through integrated verification. AI assistance supported the literature synthesis, fictional scenarios, implementation, simulation assumptions, tests, browser walkthroughs and documentation. The [contribution record](docs/contributions.md) distinguishes these activities from independent human validation.

## Licence

[MIT Licence](LICENSE) · Copyright (c) 2026 Adam Kureshi
