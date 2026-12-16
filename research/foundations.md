# P03 | Research foundations and construct mapping

**15 December 2026 · Design rationale · See the [implemented protocol](protocol.md) for final choices**

## Research question and scope

When a manager must maximise service output under budget and staffing constraints, does adding a concise reason to a deterministic recommendation improve final choices, or does it increase acceptance of both useful and harmful advice? Does any advantage persist on two new unaided problems immediately afterwards?

The first release demonstrates a controlled experiment with synthetic records. The comparison concerns the added explanation within a two-stage decision workflow. Neither arm estimates performance without advice. The proposed managerial role is a task context. Claims about practising managers require an appropriate sample.

This targeted narrative review covers organisational advice taking, human–automation interaction, explanation experiments, behavioural measurement and learning transfer. Searches used author, title and topic combinations including appropriate reliance, RAIR, RSR, algorithmic advice, managerial decisions, cognitive forcing, explanation and independent learning. Priority went to original studies, authoritative reviews and directly applicable measurement sources. Some records were available only as abstracts or excerpts. This is not a systematic search, risk-of-bias assessment or quantitative synthesis. The sources below support design choices rather than a claim of research novelty.

## 1. What the literature changes

### Managerial judgement and advice

[Simon (1955)](https://academic.oup.com/qje/article-abstract/69/1/99/1919737) provides a bounded-rationality account of choice. A manager may stop at the first feasible plan. P03 should distinguish feasibility from optimality. Include an attractive feasible alternative with lower output and a high-output option that violates a constraint. Record the type of error without inferring the decision-maker's mental strategy.

The [Bonaccio and Dalal review](https://www.sciencedirect.com/science/article/abs/pii/S0749597806000719) situates advice taking in organisational decision research. Capture the person's own choice before advice, then ask the same question against unchanged evidence. Option letters have no quantitative distance. A numerical weight-of-advice statistic would depend arbitrarily on how they were coded. The [Management Science study on incentives and framing](https://pubsonline.informs.org/doi/10.1287/mnsc.2022.02777) motivates keeping accountability, incentives, adviser description and role instructions constant.

[Lee and See (2004)](https://pubmed.ncbi.nlm.nih.gov/15151155/) distinguish the attitude of trust from its behavioural consequences. [Dietvorst et al. (2015)](https://pubmed.ncbi.nlm.nih.gov/25401381/) document avoidance after observing errors, while [Logg et al. (2019)](https://www.jennlogg.com/uploads/2/8/9/2/2892148/algorithm_appreciation__logg_minson_moore_2019_.pdf) document preference for algorithmic advice in other settings. P03 varies neither adviser identity nor explicit performance feedback. Record order and prior exposure. A programmed error may go unnoticed, so its occurrence cannot establish perceived failure or algorithm aversion.

### Explanations can persuade as well as inform

[Bansal et al. (2021)](https://www.microsoft.com/en-us/research/publication/does-the-whole-exceed-its-parts-the-effect-of-ai-explanations-on-complementary-team-performance/) found increased acceptance of advice regardless of correctness without a corresponding gain in complementary performance from explanations. [Schemmer et al. (2023), §5 and Figure 6](https://arxiv.org/pdf/2302.02187) reported higher relative AI reliance with feature-importance explanations, with no statistically detectable difference in relative self-reliance. The latter comparison does not establish equivalence. These studies use different tasks and displays. Neither estimates the effect of P03's concise managerial reasons.

[Buçinca et al. (2021)](https://arxiv.org/abs/2102.09692) show that interventions encouraging active deliberation can reduce overreliance. P03's initial commitment is itself a design feature. Give both arms that step and limit generalisations to advice shown after commitment. [Vaccaro et al. (2024)](https://www.nature.com/articles/s41562-024-02024-1) distinguish improving on a human baseline from outperforming the stronger individual decision-maker. Report the programmed adviser benchmark separately. A pre/post improvement alone cannot establish synergy.

Two rival predictions follow. A useful reason could help people detect which suggestions satisfy the objective. A persuasive reason could increase switching in both directions. Present gains and harms side by side even if the overall accuracy comparison is favourable. Retain two-sided hypotheses.

### Effort, expertise and learning

[Sweller (1988)](https://www.sciencedirect.com/science/article/pii/0364021388900237) and [Risko and Gilbert (2016)](https://pubmed.ncbi.nlm.nih.gov/27542527/) motivate competing possibilities. A concise rationale could free attention for verification or substitute for it. More text also requires reading time. Latency cannot distinguish these mechanisms. [Panadero (2017)](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2017.00422/full) situates monitoring within broader self-regulated learning. Confidence alone captures only a judgement about a choice.

[Buçinca et al. (2024)](https://zbucinca.github.io/assets/pdf/publications/bucinca2024contrastive.pdf) found benefits for independent performance from contrastive explanations addressing misconceptions compared with unilateral explanations. P03 compares a concise reason with no reason. A contrastive intervention would be a separate experiment. Following [Barnett and Ceci (2002)](https://pubmed.ncbi.nlm.nih.gov/12081085/), specify what changes on transfer. Vary surface context, labels, values and answer position while preserving the same constraint-and-optimisation rule. Remove all advice and feedback. Two immediate items give a coarse snapshot, with possible scores of 0%, 50% and 100%.

[Kahneman and Klein (2009)](https://pubmed.ncbi.nlm.nih.gov/19739881/) identify conditions for acquiring skilled judgement, including opportunities to learn predictable relationships. The short block without corrective feedback provides weak grounds for expertise claims. [Edmondson (1999)](https://dash.harvard.edu/entities/publication/13a7b031-0fdd-45ec-a7e0-2b80e2bc679f) examines learning at team level. P03 has no team process or organisational outcome.

## 2. Conceptual and measurement model

Randomised explanation availability and scheduled advice quality jointly determine what the decision-maker sees. The first choice and recommendation create an opportunity to revise. The final choice determines both accuracy and the observed transition. Subsequent initial judgements may reflect earlier exposure. Treat evaluation, comprehension, trust and effort as possible mechanisms outside the observed model.

For each unique-optimum case let I be the initial choice, A the advice, F the final choice and K the independently verified key. Require valid options and complete responses for transition measures. Preserve incomplete trials separately.

| Construct | Operational rule | Interpretation limit |
|---|---|---|
| Initial judgement | I = K | Unaided on this trial. Only the first pre-exposure choice is free of prior experimental advice if practice is neutral. |
| Final quality | F = K | Accuracy under the stated objective. |
| Net change | Final correctness minus initial correctness | Gains minus losses. Include both counts. |
| Agreement | I = A before reveal or F = A afterwards | Initial agreement gives no observable opportunity to switch to advice. |
| Adoption | F = A among I ≠ A | Consistent with uptake. Reconsideration can produce the same switch. |
| Relative AI reliance (RAIR) | F = A among I ≠ K and A = K | Beneficial adoption. The historical metric name does not describe the engine. |
| Underreliance | F ≠ K among I ≠ K and A = K | Missed correction. Separate staying from switching elsewhere. |
| Relative self-reliance (RSR) | F = K among I = K and A ≠ K | Correct retention. |
| Harmful adoption | F = A among I = K and A ≠ K | Narrow behavioural definition of overreliance. |
| Other deterioration | F differs from both K and A among I = K and A ≠ K | Loss without adoption. |
| Both initially wrong | I ≠ K and A ≠ K | Track independent recovery, adoption, retention and other errors separately. |
| Confidence | Probability the selected answer is correct, 0–100% at each stage | No default. Does not measure confidence in the adviser. |
| Calibration | Compare observed correctness with mean stated probability in prespecified groups, with counts | Sparse groups may be uninterpretable. |
| Response time | Separate initial and post-reveal elapsed intervals | Includes reading and interruptions. |
| Transfer | Unaided correctness on each novel case | Immediate near transfer only. |

The reliance measures adapt [Schemmer et al.](https://arxiv.org/abs/2302.02187) to multiple choices. Use separate flags for agreement and correctness alongside a mutually exclusive transition category. For example, if I = A = K and F differs, count a loss without attributing it to following advice. Missing responses remain missing. A zero opportunity count gives an undefined rate.

### Worked checks using invented examples

* With key B, initial B, advice A and final C, the person rejected the bad recommendation but lost the correct answer. Across ten eligible cases with seven retentions, two switches to advice and one such third-option error, RSR is 70%, harmful adoption 20% and other deterioration 10%. Using 1 − RSR would overstate harmful adoption by ten percentage points.
* If one session corrects 1/1 eligible cases and another 1/4, the pooled rate is 2/5 = 40%. The equally weighted mean among eligible sessions is (100% + 25%)/2 = 62.5%. They describe different targets. A third session with 0/0 enters the coverage count but neither rate. Report numerator, denominator and sessions with opportunities.
* With two incorrect recommendations and an illustrative independent 50% chance of being initially correct on each, the probability of no RSR opportunity is (1 − 0.5)² = 25%. Real trials may be correlated. This is a sensitivity example, not a forecast or power calculation.
* With 80% confidence on two decisions, one correct and one wrong, mean squared probability error is [(0.8 − 1)² + (0.8 − 0)²]/2 = 0.34. Mean confidence exceeds observed accuracy by 30 percentage points. The [Brier decomposition](https://github.com/scikit-learn/scikit-learn/blob/main/doc/modules/calibration.rst) explains why this score reflects more than calibration alone.

## 3. P04 and implementation lessons

Reviewed the local Psychometric Analysis Toolkit README and research files integrated_report.md, data_and_scoring_policy.md, validity_policy.md and temporal_policy.md. This was a document review without rerunning analyses.

| P04 observation | P03 action |
|---|---|
| Correcting one item direction changed the reported Extraversion alpha from .6395 to .7708 on the same 261 cases. | Independently enumerate feasible options and verify the key. Never generate the answer key from the advice output. |
| Different analyses required different eligibility rules. | Preserve every raw choice and specify a denominator for every reported statistic. Show incomplete and zero-opportunity counts by arm. |
| Six analysis scenarios explored sensitivity to scoring and eligibility. | Declare the primary weighting in advance and show alternative weighting as sensitivity analysis. |
| Synthetic repeated scores illustrated how association can coexist with disagreement. | Keep simulation records separate. Distinguish agreement, following and accuracy. |
| Source data availability and instrument permissions were considered separately. | Defer questionnaires. General AI attitudes cannot substitute for trust in this particular adviser. |

The Patient Follow-Up Navigator provides a staged presentation and session export pattern. Replace system prediction with personal choice and remove the post-reveal change in facts. The Operational Maturity Dashboard supplies managerial context only. Neither provides a validated P03 instrument.

## 4. Design recommendations and their rationale

1. Keep the approved 1 + 8 + 2 demonstration. Use common neutral practice. Assign explanation format by session, keep it fixed, and rotate the two errors across cases and positions independently of arm. Four paired schedules per arm can expose each of eight cases to incorrect advice once across schedules. Check position balance separately.
2. Revise the earlier example. The correct reason claimed a maximum while the incorrect reason merely described feasibility. Use the same factual template in both cases, such as “B fits both limits and completes 150 additional cases” and “A fits both limits and completes 120 additional cases.” Both must be true. This tests a factual justification highlighting feasibility and output. It does not explain how the optimum was found. If the intended explanation is procedural, specify a reproducible imperfect decision rule first.
3. Recommend the between-arm difference in mean final accuracy across the eight main cases as the primary comparison, expressed in percentage points. Show correct- and incorrect-advice strata alongside it. The overall result weights them 75/25. Include absolute gains and harmful adoptions per scheduled trial. Specify missing-outcome handling before any empirical use.
4. Report pooled eligible transitions as the main descriptive reliance summaries with session-weighted sensitivity results. Earlier explanations can influence later initial choices and thus eligibility. Conditional reliance contrasts need caution even with random assignment. Do not adjust the primary total-effect estimate for later initial confidence or accuracy as though they were baseline covariates.
5. For future participant work, plan uncertainty at the randomisation unit, account for repeated cases, define the target population and smallest meaningful difference, and examine opportunity coverage before sample-size selection. Eight fixed cases support narrow case-specific inference. Treat a mixed-effects model as optional pending adequate data.
6. After transfer, check whether a reason was noticed and whether the objective was understood. Preserve assigned groups for primary comparison. Review consent, privacy, intentional errors and debriefing before any participant activity. No participants, usability evaluation, empirical results or instrument validation are represented here.

### Verification before protocol freeze

Review a hand-scored transition table covering initial agreement, both-wrong cases, third-option errors, missing data and zero denominators. Check that the eight-trial net accuracy change equals gains minus losses divided by eight for complete records. Confirm that matched conditions show identical case facts and advice, with only the rationale changing. Verify that practice and transfer cannot reveal answer keys. Decide whether factual justification fits the research question, specify primary and secondary comparisons, and distinguish prototype feasibility from empirical adequacy.

The [integrated audit](../docs/stage-8-audit.md) records the subsequent verification.
