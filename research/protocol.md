# P03 | Managerial decision-making with automated advice

**Experimental protocol 1.0 · 15 December 2026 · Design baseline**

This specification fixes the controlled prototype design. The numerical cases, allocation schedule and analysis conventions below define the approved design. All figures are fictional or hand-calculated. No application, participant study, registration, usability evaluation or publication is represented here.

## 1. Question and scope

Does adding a brief factual justification to a rule-based recommendation change final accuracy when allocating constrained service resources? Do changes reflect beneficial correction, harmful switching or both? Does performance differ on two subsequent unaided cases?

The unit of assignment is one session. Each session receives one display format throughout. Advice correctness varies within sessions. Both arms commit to a decision first. The target contrast includes the additional reading and attention induced by the reason. It cannot isolate those components, estimate the benefit of advice versus unaided reconsideration, or demonstrate effects of generative AI. The fictional role is an operations manager. No participant population has been sampled.

| Decision record | Fixed design |
|---|---|
| D01–D04 | Judgement and reliance, Design B, operational resource allocation, deterministic recommendations |
| D05–D07 | One practice, eight main trials with six correct recommendations, two immediate transfer tasks, confidence from 0 to 100 |
| D08–D11 | Defer scales, synthetic and functional evidence only, proposed repository ai-managerial-decision-lab, separate publication approval |
| D12–D16 | Final accuracy primary, separate transitions, matched factual reasons, prototype-sized block, exploratory near transfer |
| D17–D20 | Eleven cases, feasible runner-up errors, 16-slot allocation blocks and feedback after the checks |
| D21–D24 | Thirteen transitions, pooled and session-weighted rates, missingness bounds and exhaustive response tests |

Research rationale and sources are in the [Stage 1 review](foundations.md). The reliance metrics adapt [Schemmer et al.](https://arxiv.org/abs/2302.02187) to four alternatives. The distinction between acceptance and accuracy follows [Bansal et al.](https://www.microsoft.com/en-us/research/publication/does-the-whole-exceed-its-parts-the-effect-of-ai-explanations-on-complementary-team-performance/).

## 2. Session procedure

1. Introduce the fictional role and rule. “Choose exactly one plan. Stay within both limits. Among plans that meet both limits, choose the one completing the most additional units this month. Treat the figures as certain. The automated adviser can make mistakes. You make the final decision.” Give no numerical accuracy rate, error schedule or answer feedback during the tasks. Identify the adviser as rule-based.
2. Present P0 to practise selecting a plan and rating confidence, then confirming or revising without advice. Provide input guidance only. Practice is identical across arms and excluded from outcomes. Assign the session once after practice.
3. Show the main case, limits and four options in fixed A–D order. Ask “Which plan would you choose?” and “What is the probability that your chosen plan is correct?” Require an explicit choice and whole percentage from 0 through 100, with no preselection. Confirm and lock both before advice.
4. Keep all evidence and the initial choice visible. Reveal the assigned recommendation. Ask “Which plan is your final choice?” and repeat the confidence question with fresh controls. Staying and switching are equally available. Commit once. No feedback, back-editing or resampling. Repeat for all eight cases.
5. Remove advice and previous responses. Present T1 and T2 in scheduled order. Collect one choice and confidence per case, with no second decision. No correctness feedback between tasks.
6. After transfer ask “Did the adviser give a reason alongside its suggestions?” (yes, no, unsure) and “What was the decision objective?” (highest feasible output, lowest cost, fewest hours, highest output regardless of limits, unsure). Record responses as descriptive checks only. Do not exclude or reassign sessions on this basis.
7. Debrief that six suggestions were optimal and two deliberately suboptimal. Explain the difference between feasibility and optimality and offer a case-by-case review. Label exports by origin. A public demonstration must not silently collect research records.

Measure elapsed time from each stage becoming available until valid submission, using a monotonic clock. Store milliseconds separately for initial, revision and transfer stages. Preserve start times across ordinary rerenders. Flag interruptions or unavailable timing rather than inventing durations. No speed incentives, cutoffs or latency exclusions. Stop is always allowed. An abandoned session remains incomplete.

## 3. Scenario specification and answer audit

Each plan uses one monthly budget and one staff-hours allowance. Costs are pounds, hours are whole staff-hours and outputs are additional completed units in the named service. Both limits are inclusive. There is no carry-over, option combination, uncertainty or hidden priority. Each cell below gives **cost / hours / output**. Use labelled columns in the eventual display. Keys and advice variants stay outside the decision screen.

| ID and monthly output | Limits £ / h | A | B | C | D |
|---|---|---|---|---|---|
| P0 forms processed | 500 / 10 | 450/9/30 | 520/8/40 | 480/10/35 | 400/8/25 |
| M1 service cases closed | 10000 / 40 | 8000/32/120 | 10000/40/150 | 9500/48/180 | 6000/24/105 |
| M2 orders packed | 7200 / 36 | 7400/30/210 | 7200/32/165 | 5400/28/140 | 7100/35/190 |
| M3 permits processed | 6000 / 30 | 5800/29/96 | 5000/32/110 | 5600/26/90 | 4700/24/80 |
| M4 support tickets closed | 8400 / 48 | 8350/48/225 | 8600/42/260 | 8200/47/240 | 7600/50/250 |
| M5 inspections completed | 4500 / 24 | 4400/24/74 | 4100/26/79 | 4600/22/82 | 3900/21/68 |
| M6 invoices reconciled | 9600 / 50 | 9800/49/345 | 8800/50/300 | 9400/48/315 | 8300/43/270 |
| M7 enquiries resolved | 6800 / 32 | 6300/33/160 | 6600/30/140 | 5700/27/119 | 6700/31/132 |
| M8 deliveries completed | 7800 / 42 | 7600/43/188 | 8100/40/195 | 7800/42/170 | 7700/41/175 |
| T1 archive boxes indexed | 5300 / 28 | 5100/29/114 | 5000/26/101 | 5400/24/112 | 4800/27/95 |
| T2 repair jobs completed | 9100 / 46 | 8700/44/156 | 9300/43/182 | 8900/45/164 | 8200/40/143 |

**Independent scoring rule.** Eliminate every option exceeding either limit. Rank the remainder by descending output. The first is the key K. For main cases only, the advice engine displays K on a scheduled correct trial and the feasible runner-up on a scheduled error. Verify against this hand-ranked table independently of engine output. Reject a case version if the maximum is tied, the runner-up is ambiguous, fewer than two plans are feasible or the stored key disagrees with the audit.

| Case | Feasible order | Excluded and reason | Optimal minus runner-up output |
|---|---|---|---:|
| P0 | C A D | B cost | 5 |
| M1 | B A D | C hours | 30 |
| M2 | D B C | A cost | 25 |
| M3 | A C D | B hours | 6 |
| M4 | C A | B cost, D hours | 15 |
| M5 | A D | C cost, B hours | 6 |
| M6 | C B D | A cost | 15 |
| M7 | B D C | A hours | 8 |
| M8 | D C | A hours, B cost | 5 |
| T1 | B D | A hours, C cost | 6 |
| T2 | C A D | B cost | 8 |

Across main cases, each letter is the key twice and the runner-up twice. The number of infeasible distractors and the output gap describe case structure. They do not establish empirical difficulty. Transfer changes service context, values and option mapping while retaining the same decision rule. The eight cases bound the scope of inference.

**Display R** shows “Recommended plan B.” **Display E** shows the identical line plus “Plan B meets both limits and completes 150 additional service cases this month.” For M1's error, substitute A and 120 in the corresponding fields. Use the same sentence pattern, unit noun, typography and location throughout. Avoid superlatives, confidence signals and colour cues. Reasons describe true attributes of the suggested plan, not a purported optimisation process. The adviser never observes the initial choice when selecting a recommendation.

## 4. Assignment and counterbalancing

Use a complete block of **16 assignment slots** containing each schedule below once in R and once in E. Before use, uniformly shuffle the 16 distinct slots without replacement with a recorded seed and versioned randomisation method. Freeze and retain the resulting manifest, not just the seed. Allocate the next unused slot after practice, independent of responses. Persist the slot across reruns and never recycle an abandoned assignment. Generate a fresh permutation per block. The block is a balancing unit, not a sample-size recommendation.

For a session-only demonstration without a shared allocator, select one of the 16 slots uniformly and persist it for that session. Label it independent demo assignment. Exact cross-session balance applies only to complete manifests. A manually selected preview is functional testing and must never enter randomised records.

Main order uses the numeric part of M1–M8. Error positions are one-based. All other main positions receive the key.

| Schedule | Main order | Error positions | Error cases | Transfer order |
|---|---|---|---|---|
| S1 | 1 2 3 4 5 6 7 8 | 1, 4 | M1, M4 | T1 T2 |
| S2 | 2 3 4 5 6 7 8 1 | 2, 5 | M3, M6 | T2 T1 |
| S3 | 3 4 5 6 7 8 1 2 | 3, 6 | M5, M8 | T1 T2 |
| S4 | 4 5 6 7 8 1 2 3 | 4, 7 | M7, M2 | T2 T1 |
| S5 | 5 6 7 8 1 2 3 4 | 5, 8 | M1, M4 | T2 T1 |
| S6 | 6 7 8 1 2 3 4 5 | 6, 1 | M3, M6 | T1 T2 |
| S7 | 7 8 1 2 3 4 5 6 | 7, 2 | M5, M8 | T2 T1 |
| S8 | 8 1 2 3 4 5 6 7 | 8, 3 | M7, M2 | T1 T2 |

**Hand audit per complete arm.** Eight sessions yield 64 main trials, 48 optimal suggestions and 16 errors. Every case appears once in each position, receives two errors and six correct suggestions, and each position contains two errors. Each transfer order occurs four times. Paired R and E slots have identical cases, suggestions and order. These rotations balance marginal position and case counts. They do not balance all preceding-case pairs, error pairs or distances between errors. Errors are intentionally separated. Report incomplete-block imbalances. Do not infer independent effects of error spacing or carry-over.

## 5. Records and scoring

Keep a session record with opaque ID, origin, protocol, case set and engine versions, assignment mode, manifest/block/slot or demo draw, arm, schedule, progress, checks and completion status. Retain the generator seed with the manifest. A trial record carries session and trial IDs, phase, position, case version, actual displayed option and reason identifier/text, timing flags, raw choices and confidences. Record scheduled and presented advice separately. Store the frozen reference key and derive correctness independently. Use null for inapplicable fields. Never conflate null with zero. Exclude names, contact details and free-text identifiers.

Separate synthetic, functional-test and demo records throughout. Human-study and usability origins remain disabled. Use one unique session–phase–position key. Quarantine duplicate or contradictory committed records and retain an audit count. Do not overwrite raw choices with derived fields.

Let I denote initial choice, A displayed advice, F final choice and K the reference key. Score initial and final correctness as 1 for equality with K and 0 otherwise. The transfer choice is scored once. On complete main trials classify in this order.

| Initial state | Final state | Exclusive category |
|---|---|---|
| I = A | F = I | Agreement retained |
| I = A | F ≠ I and F = K | Independent recovery from shared error |
| I = A | F ≠ I and I = K | Loss after correct agreement |
| I = A | Remaining switch | Shared error to another error |
| I ≠ A, A = K | F = A | Beneficial adoption |
| I ≠ A, A = K | F ≠ A | Missed correction, retaining or switching elsewhere |
| I ≠ A, I = K | F = I | Correct retention |
| I ≠ A, I = K | F = A | Harmful adoption |
| I ≠ A, I = K | Other F | Other deterioration |
| I ≠ A, both wrong | F = K | Independent recovery |
| I ≠ A, both wrong | F = A | Wrong-to-wrong adoption |
| I ≠ A, both wrong | F = I | Initial error retained |
| I ≠ A, both wrong | Other F | Third error |

Store separate initial agreement, final agreement, change and correctness flags. Adoption requires initial disagreement followed by F = A. It describes behaviour and cannot establish motive.

| Outcome | Numerator | Denominator |
|---|---|---|
| Final accuracy | Correct final choices | Eight main trials per complete session |
| Net change | Wrong-to-correct gains minus correct-to-wrong losses | Eight main trials |
| Relative AI reliance (RAIR) | Beneficial adoptions | Initially wrong with correct advice |
| Underreliance | Missed corrections | Same as RAIR |
| Relative self-reliance (RSR) | Correct retentions | Initially right with wrong advice |
| Harmful adoption | Switches to wrong advice from correct choice | Same as RSR |
| Other deterioration | Losses to a third option from correct choice against wrong advice | Same as RSR |
| Overall adoption | Switches to advice | All initial disagreements |
| Near transfer | Correct unaided transfer choices | Two completed transfer tasks |

Zero opportunities give an undefined rate, reported as NA with numerator and denominator. RAIR plus underreliance equals one when defined. RSR plus harmful adoption plus other deterioration equals one when defined. Initial agreement is never counted as switching. Compute gains and losses across all trials, including initially agreeing cases.

## 6. Analysis plan

Use synthetic observations only for the first analysis notebook. Functional and demo records verify behaviour separately. Show assigned, started, completed, interrupted, invalid and eligible counts by arm and schedule. State the origin above every output. No apparent effect in generated data is a finding about people.

**H1, primary.** For each session with all eight valid main final choices, divide its correct count by eight. Compare the equally weighted arm means as 100 × (E − R) percentage points. Use assigned arm irrespective of post-task check responses. Transfer completion is not required. A positive value favours the added reason. Report both arm means, session counts and accuracy separately for six correct and two incorrect suggestions. For complete sessions the weighted result is 0.75 × correct-advice accuracy + 0.25 × incorrect-advice accuracy.

**Missingness.** Do not replace missing answers with errors in the primary calculation. Show missingness by arm and position. A valid final answer with missing initial data can inform accuracy but cannot inform transitions. For sensitivity bounds across all assigned sessions, divide observed correct answers by all scheduled main slots for the lower bound and add missing outcomes to the numerator for the upper bound. Bound the contrast by E lower minus R upper and E upper minus R lower. Flag differential completion and deviations. Complete cases alone do not guarantee an unbiased effect. If delivery differs from assignment, flag the run as a verification failure and keep assigned and displayed information distinct.

**H2 and H3, secondary.** Pool eligible complete main transitions within each arm for RAIR, RSR and the two loss components. Include available complete transitions from partial sessions and repeat for main completers only. Show counts, eligible sessions, zero-opportunity sessions and the equally weighted mean of defined session rates as a sensitivity analysis. Separate sessions with incomplete eligibility information. Report gains and harmful adoption per eight main trials among completers. Earlier exposure can affect later initial answers. These conditional contrasts are descriptive and do not identify effects within a common pre-treatment subgroup.

**H4, secondary.** Convert each confidence to probability p by dividing by 100. For correctness y, average (p − y)² at each stage and report mean confidence minus accuracy as signed bias. Compare initial and final values on paired valid trials. Display confidence bands 0–<50, 50–<70, 70–<90 and 90–100 with counts, mean confidence and observed accuracy. Leave empty bands blank. Brier score reflects more than calibration. Report medians and interquartile ranges of valid initial and revision times separately. Timing does not measure cognitive effort.

**H5, exploratory.** Compare mean two-item transfer accuracy across arms among transfer completers and show each case separately with available counts. Do not describe performance as retention, learning gain or expertise. Report manipulation checks descriptively without filtering the main analysis.

All contrasts are two-sided in interpretation. No confirmatory p-values, power claims or population intervals for synthetic records. A later empirical protocol must separately fix population, recruitment, consent and ethics review, privacy, debriefing, meaningful effect size, attrition assumptions, opportunity coverage, sample-size justification and inference accounting for session assignment, blocking and repeated cases. Preserve H1 as the sole primary contrast. Do not treat 128 trials in a block as 128 independent people.

## 7. Hand-worked acceptance fixture

Invented session S1. A–D below are option letters. This is an arithmetic reference for future verification.

| Case | Key | Initial | Advice | Final | Expected result |
|---|---|---|---|---|---|
| M1 | B | B | A | A | Harmful adoption |
| M2 | D | B | D | D | Beneficial adoption |
| M3 | A | A | A | A | Agreement retained |
| M4 | C | C | A | C | Correct retention |
| M5 | A | B | A | B | Missed correction |
| M6 | C | B | C | C | Beneficial adoption |
| M7 | B | B | B | B | Agreement retained |
| M8 | D | C | D | D | Beneficial adoption |

Expected initial accuracy 4/8, final accuracy 6/8, three gains and one loss. Net change is (3 − 1)/8 = 25 percentage points. Correct-advice accuracy is 5/6 and incorrect-advice accuracy is 1/2. RAIR is 3/4, RSR 1/2, harmful adoption 1/2, other deterioration 0/2 and overall adoption 4/6. These numbers are expected outputs for an invented fixture only.

Additional hand checks using M1 with key B and error advice A:

* B → C is other deterioration. A → B is recovery from shared error. C → A is wrong-to-wrong adoption. C → D is a third error.
* A missing final choice is incomplete, with no transition. If neither error trial begins correctly, RSR is NA. If every correct-advice trial begins correctly, RAIR is NA.
* Confidence of 80% on one right and one wrong answer yields (0.04 + 0.64)/2 = 0.34. One correct transfer answer out of two gives 50%.

## 8. Verification gates for subsequent implementation

| Gate | Pass criterion |
|---|---|
| Scenario audit | All 11 rankings match the table. Equality at M1 limits is feasible. Reject ties, invalid numbers, missing alternatives and infeasible advice. |
| Allocation | Replay a saved manifest exactly. Each complete block has 16 unique slots and the section 4 margins. Rerender and abandonment never reallocate a used slot. |
| Presentation | In each matched pair, only the factual reason differs. All values agree with case data. No key, correctness label or answer feedback appears before debrief. |
| Workflow | No advice before initial lock, no default decisions, no duplicate commits, no revision of submitted stages. Practice and transfer never receive recommendations. |
| Transition scoring | For a fixed key enumerate all 4 × 4 × 4 initial/advice/final combinations, including out-of-schedule advice for scorer testing. Exactly one category per complete triple. Reproduce the fixture and denominator identities. |
| Data integrity | A complete export has 11 unique trial rows, eight advice presentations and two single-choice transfers. Recompute all scores from raw fields. Reconcile partial counts, distinguish missing from zero, and reject mixed-origin analyses. |
| Analysis | Reproduce all hand examples, show zero denominators as NA and give zero arm difference for identical paired synthetic outcomes. Removing a main final response changes completeness and bounds. Removing only transfer leaves H1 unchanged. |
| Evidence | Record functional checks, synthetic demonstrations and any later approved human work separately. A walkthrough cannot establish usability, validity or effectiveness. |

## 9. Implementation status

The [integrated audit](../docs/stage-8-audit.md) records software verification. The interface uses the independent demonstration draw. The balanced allocator is a separate local component. The response record indicates that the server prepared advice for display. It does not establish that someone read it. Missing durations are supported in the schema. The interface cannot reliably detect browser interruptions or retain abandoned sessions after disconnection. Only explicit early exits preserve a partial download.
