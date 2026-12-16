# P03 · Stage 8 integrated verification and methodological audit

16 December 2026 · Protocol 1.0 · Local verification only

## Scope and evidence

This review follows a fictional decision through the Streamlit interface, downloaded records and score reconstruction. A separate path generates synthetic-only inputs for the notebook. Tests explicitly require the analysis to reject demo and functional records. No human participants, user research, external deployment or publication were involved.

| Protocol gate | Check and outcome |
|---|---|
| V01 · Scenario audit | All 11 rankings and gaps agree with the independent Stage 2 table and competitor-count solver. Inclusive limits and invalid rankings are tested. |
| V02 · Assignment | Complete manifests and replays cover the eight schedules crossed with R and E. Each case and position receives two errors per arm. Concurrent duplicates, exhausted blocks and incompatible manifests are tested. The browser runs independent demo draws. |
| V03 · Presentation | All 64 matched R/E pairs share the suggested option and line. E alone includes the factual justification. [Chrome example](verification/reveal.png) |
| V04 · Workflow | Automated browser runs completed R/S1 and E/S8. Both handled 20 committed choices with confidence from practice through transfer. AppTest also exercises blank controls, locking, stale submissions and discard. [Transfer screen](verification/transfer.png) |
| V05 · Scoring | 256 key-specific response combinations cover all 13 categories. A new integration test uses correct initial answers and follows every suggestion across all 16 slots. Exactly two harmful switches yield 6/8 final accuracy, −25 percentage points change, zero self-retention and undefined beneficial adoption. Both unaided decisions remain correct. These are test expectations. |
| V06 · Data integrity | Chrome saved both CSVs for completed runs and an early exit after M3's initial answer in R/S3. The latter preserved revealed advice, left the final answer blank and retained 11 positions. Trial answers and confidences matched the automated inputs. Independent audit passed. [Narrow screen](verification/narrow.png) |
| V07 · Analysis | Each CSV pair is now rechecked on entry to analysis before numeric conversion. Tests reject changed keys, arm, accuracy and simulation index. The notebook's 128-session example, alternative rules and missing-outcome bounds use synthetic records only. |
| V08 · Evidence | Automated browser downloads carry the interface's demo label. Test-only sessions carry functional_test. Neither enters the synthetic analysis. The synthetic S1 example is a hand-scored fixture, separate from the generated experiments. |

## Reproduction

From the project directory on Windows with Python 3.13, use a new environment. The following commands use that environment's Python explicitly.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q -W error
.\.venv\Scripts\python.exe run_notebook.py --check
```

The clean environment passed dependency consistency checks and 160 tests. The final isolated replay matched all saved outputs, including tables and PNGs, without replacing the notebook. The runner verifies the kernel environment. Earlier runs flagged first-cell and chart-cell differences and one diagnostic run exceeded the cell timeout. The runner now prepares the font cache outside the notebook, allows 600 seconds per cell and compares both sides in notebook storage format. We did not isolate a single cause for the earlier differences. Exact visual bytes can differ with a different renderer or fonts. Investigate any mismatch before regenerating outputs.

The clean-environment Chrome repeat completed E/S7 and verified a separate narrow-screen early exit. Browser-test packages were installed in a separate test folder. The normal application does not require Playwright.

For the optional browser test, use an existing local Google Chrome installation and install the separate test dependency. This check starts a temporary loopback server and closes it afterwards. The default temporary folder discards the scripted downloads and screenshots on exit.

```powershell
.\.venv\Scripts\python.exe -m pip install playwright==1.66.0
.\.venv\Scripts\python.exe browser_check.py
```

The random demo draw may change the schedule and display between runs. Automated screenshots were inspected at 1280 × 850 and 390 × 850. At the narrower width the evidence table fits, but the limits may require scrolling back up after a submission. A first narrow-screen navigation timed out. Waiting for the rendered controls after DOM readiness resolved that test timing issue.

## Methodological interpretation

* **Primary comparison.** Each complete main session contributes equally to E minus R. Incomplete transfer does not remove an otherwise complete main session. Bounds use all assigned main slots. Complete-case estimates can still be biased by selective attrition.
* **Meaning of assistance.** Both conditions provide deterministic advice after commitment. The contrast includes the added text and attention it may attract. There is no unaided reconsideration arm or generative model. A switch records behaviour and cannot establish motive or trust.
* **Reliance.** Report opportunity counts, missing eligibility and conditional rates together. Earlier exposure can change who becomes eligible. Two erroneous suggestions per session give limited individual resolution. Third-option losses are implemented and tested, although the current synthetic generator only stays or follows.
* **Transfer and calibration.** Two immediate unaided choices cannot establish durable learning. Confidence is mechanically generated. The synthetic generator assumes no learning or scenario difficulty effect. Timing includes browser and interruption delays. No human response-time or calibration claims follow.
* **Provenance and scope.** The synthetic analysis uses independently drawn slots. Exact block balance applies only to the separate complete manifests. Counts of 128 simulated sessions and 128 main presentations per full allocation block have different units. The analysis uses the former. Checks detect inconsistent records but cannot authenticate coordinated alterations.
* **Before empirical work.** Establish ethics and privacy arrangements, recruitment and population criteria, sample-size and opportunity planning, handling of attrition and repeated cases, and a prespecified inferential analysis. Validate the scenarios and usability with appropriately approved human work. No claims of reliability, population effects or commercial readiness are supported here.

The owner chose the research direction and accepted the earlier design. AI assistance implemented and exercised the checks and drafted this audit. This is an internal software and methods review, with no independent peer review.
