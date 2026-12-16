# P03 CSV dictionary · schema 1.0

Each pair describes one closed session. UTF-8, comma-separated, header first, decimal point, blank for missing or inapplicable. Read identifiers and versions as strings. Boolean flags use 1 and 0. Confidence uses integer percentages. Accuracy and reliance use fractions. Preserve file order and the original CSVs when opening copies in spreadsheet software.

## Common fields

| Fields | Meaning |
|---|---|
| schema_version, protocol_version, engine_version, case_version | Export layout, approved protocol, advice rule and scenario release |
| case_sha256 | SHA-256 of the exact scenarios_v1.csv bytes, including line endings |
| session_id | Random UUID hex shared by both files. The synthetic example uses a reserved fixed ID |
| data_origin | The interface writes demo. Offline checks may use functional_test or synthetic. Keep origins separate |
| assignment_mode, draw | independent_draw with zero-based slot 0–15 after practice. Before assignment use unassigned with blank draw. Synthetic fixtures set a known draw for reproducibility |
| arm, schedule | R recommendation only, E with explanation. Schedules 1–8. Both blank before assignment |
| step, session_status | complete at 22. ended_early records interrupted step 1–2 practice, 3–18 main, 19–20 transfer or 21 checks |

## Trials

A complete run contains 11 rows. After assignment include every planned position even if never reached. Before assignment only P0 is defined. Session plus phase plus position must be unique. The file is a snapshot of committed responses, not a log of keystrokes.

| Fields | Meaning |
|---|---|
| trial_id, phase, position, scenario_id | Session ID plus case ID, practice/main/transfer, one-based position within phase, P0/M1–M8/T1–T2 |
| reference_option | Verified optimal letter, included even for unvisited cases. Exports are terminal to avoid revealing answers during a run |
| missing_reason | Blank if complete, not_reached for future slots, awaiting_initial, awaiting_final or awaiting_transfer for the interrupted slot |
| scheduled_option, displayed_option | Planned suggestion and suggestion recorded at reveal. The latter is blank before lock. Both blank outside main cases. Display state cannot establish that someone read the suggestion |
| explanation, advice_correct | Exact E reason when revealed, and whether revealed advice matches the key in either arm |
| initial_choice, final_choice | A–D. Transfer uses only final_choice |
| initial_confidence, final_confidence | 0–100, including genuine zero. Transfer uses final_confidence |
| initial_ms, final_ms, timing_missing | Elapsed milliseconds per submitted stage. A missing time on a submitted response sets the flag. Zero is valid. No interrupted duration is imputed. Timing includes interface overhead and possible pauses |
| initial_correct, final_correct | Observed choice equals key. Missing answers remain blank |
| initial_agreement, final_agreement, changed | Equality with displayed advice at each stage and whether the two choices differ, when observable |
| category, adopted | Complete main transitions only. Adoption requires initial disagreement followed by choosing the advice |

The 13 categories distinguish agreement_retained, shared_recovery, agreement_loss, shared_other_error, beneficial_adoption, missed_correction, correct_retention, harmful_adoption, other_deterioration, independent_recovery, wrong_adoption, initial_error_retained and third_error. Shared means the initial choice matched advice. Third error means both were wrong and distinct and the final choice was another wrong option.

## Session

| Fields | Meaning |
|---|---|
| reason_check, objective_check | Post-task responses. Blank before submission. Unsure is a valid response |
| main_observed, main_accuracy | Count of final main choices and fraction correct when all eight are present |
| lower, upper | Assigned-session accuracy bounds. Correct count divided by eight, then correct plus missing divided by eight |
| gains, losses, change | Counts of wrong-to-right and right-to-wrong paired decisions. Net difference divided by eight only for eight paired main decisions |
| transfer_accuracy | Fraction correct when both independent choices are present |
| rair, underreliance | Beneficial adoption and missed correction among initially wrong decisions with correct advice |
| rsr, harmful, other | Correct retention, harmful adoption and third-option deterioration among initially correct decisions with incorrect advice |
| adoption | Switches to advice among initial disagreements, including both-wrong disagreements |

Each reliance field has companion _n and _d columns for numerator and denominator. Only complete main transitions contribute. A zero denominator yields a blank rate and counts 0/0. A zero numerator with a positive denominator yields 0. Practice never affects session scores.

## Verification and limits

The independent checker reads one pair in schedule order, uses a frozen answer table and transition grid, and recomputes scores from choices. It checks identity, assignment, versions, timing formats, missingness and advice against the scenario source. Reject invalid pairs and retain the originals separately for inspection. These consistency checks do not authenticate files or detect every coordinated alteration. The UI cannot skip a locked initial answer or silently create isolated missing responses. Contradictory histories are rejected. Unsubmitted entries, discarded sessions and browser resets cannot be recovered. No server-side response archive exists.
