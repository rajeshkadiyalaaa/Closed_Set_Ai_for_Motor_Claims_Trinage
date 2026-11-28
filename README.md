# Closed-set AI for motor-claims triage: benchmark and experiments

Code for a study of AI-assisted triage of motor-insurance claims. Each claim pairs a real damage photograph with a claim record and is routed by a published handling policy to one of three routes: approve (fast track), audit, or refer to a person. The repository builds the 1,000-claim benchmark from public sources, scores it with a closed-set decision model and with comparison systems, and produces every table and figure in the paper from saved results.

## Repository layout

| Path | What it holds |
|---|---|
| `benchmark_spec/benchmark_config.json` | Frozen configuration: every threshold, quota, cost and the random seed. The single source of truth for the benchmark |
| `benchmark_spec/benchmark_spec.md` | Full specification of the handling policy, case design, allocation, splits and file schemas |
| `benchmark_spec/verify_benchmark.py` | Independent verifier. It recomputes every design fact from the raw sources and checks the built benchmark (shares no code with the builder) |
| `benchmark/` | Deterministic builder (`build_benchmark.py`) and its modules: source checks, image facts, the policy, amounts, degradation, allocation, splits and output writing. `tests/` holds unit tests of the policy |
| `experiments/FROZEN_PROTOCOL.md` | Analysis protocol, frozen before any model call. Its SHA-256 and that of the question sets are in `experiments/results/freeze_record.json` |
| `experiments/question_sets.json` | The policy questions and the generic questions sent to the models |
| `experiments/api_scoring.py` | Sends each claim to the models and saves their answers |
| `experiments/clip_features.py` | Image and text embeddings for the trained comparison models |
| `experiments/models.py`, `common.py` | Shared systems, confidence gate, metrics, statistics, paths and data loading |
| `experiments/run_cross_validation.py` | Grouped 5 × 5 cross-validation of every system |
| `experiments/frozen_analyses.py` | Analyses fixed in the protocol (E1 to E10) |
| `experiments/posthoc_analyses.py` | Post hoc and exploratory analyses, from saved outputs only |
| `experiments/tune_b4.py` | Nested tuning of the trained fusion model B4 (post hoc) |
| `experiments/amount_sweep.py`, `amount_sweep_score.py` | Exploratory sweep of claimed amounts and its scoring |
| `experiments/measure_timing.py` | Latency and token use of the two models |
| `experiments/make_tables.py`, `make_figures.py` | Every table and figure, generated from `experiments/results/`. No number is typed by hand |
| `experiments/results/` | Saved model answers (`scores_*.jsonl`) and all analysis results (`*.json`). Files named `posthoc_*` are post hoc |
| `experiments/tables/`, `experiments/figures/` | Generated tables (Markdown) and figures (PDF and PNG) |

## Data

The benchmark is built from two public sources, which are **not redistributed here**:

- **Claim records:** *Auto Insurance Claims Data* (1,000 rows), from Kaggle. The page states no licence.
- **Damage photographs:** the CarDD car damage dataset (Wang, Li and Wu 2023, *IEEE Transactions on Intelligent Transportation Systems*), which may not be redistributed. Request it from its authors.

Place the source files as below. The folder name is fixed by the frozen configuration, and the builder checks each file's SHA-256 against it.

```
Orginal_Datasets/
├── insurance_claims.csv
└── CarDD_release/CarDD_COCO/   (train2017/, val2017/, test2017/, annotations/)
```

The built benchmark goes to `dataset/`. Both folders are git-ignored.

## Reproducing the results

Python 3.12. Install the dependencies:

```bash
pip install -r requirements.txt
```

1. **Build and verify the benchmark.** The build is deterministic: two builds give byte-identical cases, metadata and images.

   ```bash
   cd benchmark && python build_benchmark.py --config ../benchmark_spec/benchmark_config.json --out ../dataset && cd ..
   python benchmark_spec/verify_benchmark.py
   python -m unittest discover -s benchmark/tests
   ```

2. **Re-run the analyses.** The model answers used in the paper are saved in `experiments/results/scores_*.jsonl`, so no API calls are needed. Run from `experiments/`: `clip_features.py`, then `run_cross_validation.py`, then the analysis scripts (each script's docstring lists its arguments), then `make_tables.py` and `make_figures.py`. Intermediate files go to `experiments/cache/` (git-ignored).

3. **Score claims again (optional).** `api_scoring.py` calls the Google Gemini API and needs a key in the `GEMINI_API_KEY` environment variable. New calls will not exactly reproduce the saved answers.

## Notes

- The frozen configuration writes paths as `Version_2/...`, the folder name used when it was frozen. The code resolves them against the repository root. The configuration and protocol are kept byte-identical so that their recorded hashes still match. In the specification, only file names and the opening summary were updated to match this repository.
- Case identifiers have the form `v2-0001` to `v2-1000`, as fixed by the frozen configuration.

## Licence

The code and the files in this repository are released under the [MIT licence](LICENSE). The licence does not cover the source data (the Kaggle claim records and the CarDD photographs), which remain under their own terms and are not included here.
