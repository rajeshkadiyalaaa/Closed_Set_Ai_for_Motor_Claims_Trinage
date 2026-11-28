# Frozen experiment protocol (Version 2)

This protocol was frozen **before any case was sent to a model**. Its date and the SHA-256 of `question_sets.json` are recorded at the end of this file. Every analysis not listed here is reported as exploratory.

## Data
- `Version_2/dataset` v2.1 (verified: 90 of 91 checks pass, deterministic rebuild).
- 1,000 cases built from 685 distinct claims. Labels: 500 Auto-Approve, 150 Reject_Fraud_Audit, 350 Escalate_Human.
- Model inputs:
  - the image file as stored;
  - `claim_description`;
  - eight numeric fields as labelled text (`common.numbers_block`).
- `metadata.jsonl` is never shown to any model.

## Systems
| ID | System |
|---|---|
| S-policy | Gemini Decision 1 (`gemini-decision-1`) answering the **policy** question set (8 questions), plus a combiner and gate |
| S-generic | Gemini Decision 1 answering the **generic** question set (5 questions), plus a combiner and gate |
| S-zero | The routing question of S-policy alone, with no combiner |
| VLM | Gemini 3.8 Flash (`gemini-3.8-flash`, thinking budget 0, temperature 0, medium media resolution) answering the policy question set, with a probability for every option, plus the same combiner and gate |
| B1 | TF-IDF (1–2-grams) on `claim_description` + logistic regression |
| B2 | XGBoost on the eight numeric fields |
| B3 | Frozen CLIP ViT-B/32 image embedding + logistic regression |
| B4 | XGBoost on CLIP + 64-component SVD of TF-IDF + standardised numbers (early fusion) |
| ORACLE | The published handling policy applied to the true metadata facts: an upper reference, not a model |
| ESC | Escalate every claim |

## Combiner and gate
- **Combiner:** multinomial logistic regression (L-BFGS, `max_iter` 20,000) on the answer probabilities:
  - 3 route probabilities;
  - 7 check probabilities (policy set) or 4 (generic set).
- **Combiner regularisation:** `C ∈ {0.01, 0.1, 1, 10, 100}`, chosen by log loss on the training data's cross-fitted predictions. In cross-validation it is fixed at `C = 10`.
- **Gate:** confidence only. Automate the predicted route if it is Approve or Audit and its probability is at least τ, otherwise escalate.
- **Threshold:** τ ∈ {0, 0.05, …, 1}, chosen to minimise mean cost, with ties going to higher coverage. It is selected from cross-fitted predictions inside the training data, so test or held-out folds never inform it.
- **Default cost:** misrouting weights (10, 4, 1).
- **Baseline hyperparameters, fixed in advance:**
  - B1 and B3: `C = 10`;
  - B2 and B4: depth 6, 200 trees, learning rate 0.05, subsample 0.9, column subsample 0.9;
  - B4: SVD with 64 components.

## Protocols
1. **Primary: grouped repeated cross-validation.** 5 repeats × 5 folds (`StratifiedGroupKFold`, groups = `source_claim_row`, seeds 100–104), over all 1,000 cases.
2. **Secondary: the fixed split** (train 600 / val 200 / test 200). Models are fitted on train, and C and τ are chosen on val. Test is scored once per system.
3. **Learning curve.** Grouped stratified subsamples of the training split, sizes {25, 50, 100, 200, 400, 600}, ten draws each, evaluated on val + test (400 cases).

## Statistics
- **CV differences:** the Nadeau–Bengio corrected resampled *t*-test over the 25 fold-level differences (variance factor 1/25 + 0.25, 24 df).
- **Test split:** exact McNemar tests on accuracy.
  - Confirmatory family, with Holm correction: S-policy vs B4, S-policy vs VLM, S-policy vs B3, S-policy vs B1.
  - All other tests are exploratory.
- **Bootstrap intervals** resample **claims (groups)**, not cases (5,000 resamples).
- **Calibration:** ECE with 10 bins, against the 95th percentile of ECE under perfect calibration (1,000 simulations); also the Brier score and AURC over Approve/Audit predictions.

## Planned analyses
| ID | Analysis |
|---|---|
| E1 | Main comparison: accuracy, macro-F1, ECE, Brier, AURC, gated cost, straight-through share, wrong approvals; per label and **per reason** |
| E2 | Ablations: drop the image, the text or the numbers (re-queried); drop each policy question (refit); zero-shot routing vs combiner |
| E3 | Policy vs generic questions (CV difference), plus the learning curve |
| E4 | Per-question perception: the AUC of each policy answer for its rule, using metadata rule indicators |
| E5 | Photo-quality counterfactual: score the clear source photo for every mild and every `photo_unusable` case. Report label flips caused by mild degradation alone |
| E6 | Economics: break-even map over the cost of a wrong approval {5, 10, 20, 30, 50} × the human handling cost per touch {0.25, 0.5, 1, 2}, under the handling model in `common.handling_cost`. Thresholds are re-selected per cell. Also reviewer touches per 1,000 claims |
| E7 | Consumer impact: delay of honest claims by photo quality (paired with E5), wrongful audits, and error and audit parity by sex and age band (<35, 35–49, ≥50) |
| E8 | Reason codes: for each case predicted Audit or Escalate, the rule whose question answer most contradicts the claim. Report its agreement with the true `primary_reason` |
| E9 | Same-day stability: re-send the 200 test cases (policy set). Report gated-decision agreement, flip directions and the maximum probability change |
| E10 | Efficiency: 100 test cases, Decision 1 and the VLM called alternately, one request at a time. Report median and p90 latency, tokens and US$ per 1,000 claims at list prices |

## Freeze record
- Frozen: 2026-11-27 (before any scoring call).
- `question_sets.json` SHA-256: recorded in `results/freeze_record.json`.
