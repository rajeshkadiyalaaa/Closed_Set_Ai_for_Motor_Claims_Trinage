# Claim-Triage Benchmark: Full Specification (revision 2.1)

Every number in this document comes from `benchmark_config.json`, the single source of truth. If this text and the config ever disagree, the config wins.

## Contents
1. Design principles
2. Sources and what may be used from them
3. Derived image facts: visible extent and photo angle
4. The handling policy: how a case gets its label
5. Generated values: claimed repair amount
6. Photo quality: mild and severe degradation
7. Case design: the ten reasons and how to build each one
8. Allocation procedure
8a. Row reuse rules (revision 2.1)
9. Splits
10. Output files and exact schemas
11. Build report
12. Acceptance checks
13. Worked examples

---

## 1. Design principles

Every rule below serves one of these principles:

| Principle | Rule that enforces it |
|---|---|
| Photo quality alone must not predict the label | Mild degradation is applied to 20% of every class; severe degradation is one documented escalation reason among six |
| Every label can be decided from the inputs | Every label is decidable from the model inputs plus the published policy; no hidden flag decides a label |
| Damage size is measured, not guessed | Pixel-mask area plus damage type, with a gap between buckets; borderline photos are never used |
| Text and photo never contradict each other by accident | Make and model are removed from the text |
| Amounts follow severity | The repair amount is generated from a documented cost model tied to the reported severity |
| Realistic scope | Scope is first-party vehicle damage; injury fields are excluded; approvals are small claims under a fast-track limit |
| Reproducible labels | One deterministic script, a fixed seed, a provenance file and a build report |
| No leakage between splits | Splits are grouped by source claim row |

## 2. Sources

### 2.1 Claims: `insurance_claims.csv` (Kaggle Auto Insurance Claims, 1,000 rows, 40 columns)

Identify a source row by `source_claim_row` = its 0-based position in the CSV after reading it with `pandas.read_csv` with default options (the first data row is 0).

**Used as-is** (copied verbatim, never edited):
`incident_type`, `collision_type`, `incident_severity`, `police_report_available`, `authorities_contacted` (NaN shown as "none"), `property_damage`, `policy_deductable`, `policy_annual_premium`, `age`, `months_as_customer`, `auto_year`, `witnesses`, `number_of_vehicles_involved`.

**Kept in metadata only, never in model inputs** (for later fairness and sanity analyses): `fraud_reported`, `insured_sex`.

**Never used anywhere in the dataset:**
- `auto_make` and `auto_model`: CarDD has no make or model labels, so they would contradict the photo.
- `insured_hobbies`: an artefact of the source data; chess and cross-fit appear to "predict" fraud.
- `total_claim_amount`, `vehicle_claim`, `injury_claim`, `property_claim`: incoherent with severity in the source data, and replaced by the generated amount (Section 5).
- `bodily_injuries`: scope is vehicle damage only.
- `policy_number`, `insured_zip`, `incident_location`, every date, `_c39`, and all other columns.

The source data has known quirks, so do not "fix" them. Theft and parked-car claims are only trivial or minor; collisions are never trivial; `collision_type` is "?" exactly for parked cars and thefts.

### 2.2 Images: CarDD (`CarDD_release/CarDD_COCO`)

- 4,000 JPEGs in `train2017/`, `val2017/` and `test2017/`, with COCO annotations in `annotations/instances_{train,val,test}2017.json`.
- 8,740 annotations in six categories: dent, scratch, crack, glass shatter, lamp broken, tire flat.
- `annotations/image_info.xlsx` has, per `file_name`, a `shooting angle` column (front, rear, side or inside), plus colour and a complete/partial flag.

Use the CarDD subset folder only to locate a file. CarDD's own train/val/test split has no meaning in this benchmark.

### 2.3 Integrity

Before building, compute the SHA-256 of each source file listed in `config.source_sha256` and stop if any differs. Never write inside `Orginal_Datasets/`.

## 3. Derived image facts

### 3.1 Mask area fraction
For each image:
1. Make a blank `PIL.Image.new("1", (width, height), 0)` canvas, using width and height from the COCO `images` entry.
2. For every annotation of that image, and every polygon in its `segmentation` list with at least 6 numbers (3 points), call `ImageDraw.Draw(canvas).polygon(polygon, fill=1)`.
3. Set `mask_area_fraction = numpy.asarray(canvas).mean()`, the fraction of pixels covered by the union of all masks.

Also record `n_instances` (the number of annotations) and `damage_types` (the sorted unique category names).

### 3.2 Visible extent bucket
Check these in order:
1. **localized** if `damage_types ⊆ surface_types` and `area ≤ 0.08` and `n_instances ≤ 2`;
2. otherwise **extensive** if (`damage_types ∩ structural_types ≠ ∅` and `area ≥ 0.15`) or `area ≥ 0.30`;
3. otherwise **moderate** if `0.12 ≤ area ≤ 0.25`;
4. otherwise **ambiguous**. Never use ambiguous images.

Expected pool sizes, which you can use as a sanity check: localized 544, moderate 738, extensive 1,806 and ambiguous 912. The extensive count includes 10 "inside" photos, which are excluded by angle.

### 3.3 Photo angle
`photo_angle` is the `shooting angle` value from `image_info.xlsx`. Use only front, rear and side, and never use "inside" images.

## 4. The handling policy

A case's **triggered rules** are the rules in the list below that fire. Its **primary reason** is the first triggered rule in `config.rule_precedence`. If no rule fires, the primary reason is `eligible_fast_track` when the approval conditions hold, and `appraisal_required` otherwise. The label is `reason_to_label[primary_reason]`.

Inputs to the rules:
- `sev` = `incident_severity`
- `it` = `incident_type`
- `col` = `collision_type`
- `pol` = `police_report_available`
- `ext` = visible extent
- `ang` = photo angle
- `q` = photo quality (clear, mild or severe)
- `amt` = claimed repair amount
- `ded` = `policy_deductable`
- `ref` = `median_by_extent[reference_extent_by_severity[sev]]`

| # | Rule (reason) | Fires when | Label |
|---|---|---|---|
| 1 | `photo_unusable` | `q == "severe"` | Escalate |
| 2 | `theft_unverifiable` | `it == "Vehicle Theft"` | Escalate |
| 3 | `total_loss_valuation` | `sev == "Total Loss"` | Escalate |
| 4 | `severity_overclaim` | `sev == "Major Damage"` and `ext == "localized"` | Audit |
| 5 | `angle_mismatch` | `collision_to_angle[col]` is not null and differs from `ang` | Audit |
| 6 | `amount_inflated` | `amt / ref > 2.5` | Audit |
| 7 | `scope_review` | `sev` is Trivial or Minor Damage and `ext == "extensive"` | Escalate |
| 8 | `liability_unclear` | `it == "Multi-vehicle Collision"` and `pol == "?"` | Escalate |
| 9 | `eligible_fast_track` | no rule 1–8 fires, `ext` is in `severity_compatible_extent[sev]`, `sev` is Trivial or Minor Damage, `amt ≤ 10000` and `amt ≥ ded + 200` | Approve |
| 10 | `appraisal_required` | no rule 1–8 fires and rule 9 does not hold | Escalate |

Rules 9 and 10 are outcomes, not triggers. "Triggered rules" means only rules 1–8.

What each audit rule means for the paper:
- **Rule 4** is the image–text check: the photo contradicts the reported severity.
- **Rule 6** is the number–text check: the amount contradicts the reported severity.
- **Rule 5** is a new image–text check: the photo shows a different side of the car than the reported collision.

**Design goal:** in at least 95% of cases (`min_share_single_trigger`), exactly one rule fires (the intended one), or none for the two outcome reasons. Build cases so that only the intended rule fires. This keeps every label explainable by one reason, and it is what makes the paper's reason-level analysis valid.

## 5. Generated values: claimed repair amount

`claimed_repair_amount` is the only generated input value.
1. Set `basis = median_by_extent[reference_extent_by_severity[sev]]`. The amount follows the reported severity, not the photo.
2. **Normal draw:** `amt = basis × exp(N(0, 0.35))`, clipped to `[0.5 × basis, 2.0 × basis]`, then rounded to the nearest 10.
3. **Inflated draw** (only for `amount_inflated` cases): `amt = basis × Uniform(3.0, 4.6)`, rounded to the nearest 10. Record the factor. Inflated cases come **only from Trivial- or Minor-damage rows** (`row_eligibility.amount_inflated`), so the inflated amounts (US$7,500–23,000) fall *inside* the range of normal amounts (up to US$24,000). This makes sure the amount alone never reveals an inflated claim: a model has to compare the amount with the reported severity, which is the number–text check the paper studies. The verifier enforces this with `amount_shortcut_guard`.
4. Every case needs `amt ≥ ded + 200`. If a draw fails, redraw with the same random generator, up to 50 times, then pick a different source row.

Normal draws never exceed 2 × basis, so rule 6 can never fire by accident. Inflated draws are at least 3 × basis, so it always fires.

## 6. Photo quality

- **Clear** (`q = "clear"`): copy the source JPEG bytes unchanged. The output SHA-256 must equal the source SHA-256.
- **Mild** (`q = "mild"`): exactly `mild_share_per_label` (20%, ±3 points) of the non-severe cases within **each** label. Choose one op uniformly from the list below, so each op's share is within ±10 points of 1/3:
  - blur: `ImageFilter.GaussianBlur(radius)` with radius in [2.0, 3.0];
  - low_light: `ImageEnhance.Brightness(img).enhance(factor)` with factor in [0.55, 0.70];
  - jpeg: re-encode as JPEG with quality an integer in [12, 20], then reopen.

  Mild never changes the label.
- **Severe** (`q = "severe"`): only for `photo_unusable` cases. Choose one op uniformly from:
  - blur with radius in [14, 20];
  - low_light with factor in [0.18, 0.28];
  - corner_crop: keep a corner region of area fraction f in [0.15, 0.22], with width `round(W·√f)`, height `round(H·√f)` and a uniformly chosen corner.
- Save degraded images as RGB JPEG at quality 95. Record the op and its exact parameters.

## 7. Case design

Quotas come from `config.reason_targets`, which sum to 1,000. For each reason, these are the attributes a case must have so that exactly the intended rule fires:

| Reason | Source rows (`sev`, `it`, `col`, `pol`) | Image (`ext`, `ang`) | Amount | Quality |
|---|---|---|---|---|
| `eligible_fast_track` (500) | Trivial or Minor; not theft; not (Multi-vehicle and `pol == "?"`) | `ext` compatible with `sev`; `ang` matches the collision side, or any angle when `col == "?"` | normal, ≤ 10,000 | clear or mild |
| `severity_overclaim` (75) | Major; not (Multi-vehicle and `pol == "?"`) | localized; angle matches | normal | clear or mild |
| `angle_mismatch` (45) | Minor (not theft) or Major; `col` known; not (Multi-vehicle and `pol == "?"`) | `ext` compatible with `sev`; angle differs from the collision side | normal | clear or mild |
| `amount_inflated` (30) | **Trivial or Minor only**; not theft; not (Multi-vehicle and `pol == "?"`) | compatible; angle matches (or any if `col == "?"`) | inflated | clear or mild |
| `photo_unusable` (60) | Base attributes that would otherwise be `eligible_fast_track` (at least 30%) or `appraisal_required` (the rest) | as for that base | normal | **severe** |
| `theft_unverifiable` (45) | Vehicle Theft | `ext` compatible with `sev` (localized or moderate); any angle | normal | clear or mild |
| `total_loss_valuation` (50) | Total Loss; not (Multi-vehicle and `pol == "?"`) | extensive; angle matches | normal | clear or mild |
| `scope_review` (30) | Trivial or Minor; not theft; not (Multi-vehicle and `pol == "?"`) | extensive; angle matches (or any if `col == "?"`) | normal | clear or mild |
| `liability_unclear` (70) | Multi-vehicle and `pol == "?"`; Minor or Major | compatible; angle matches | normal | clear or mild |
| `appraisal_required` (95) | Major; not (Multi-vehicle and `pol == "?"`) | extensive; angle matches | normal | clear or mild |

"Angle matches" means `ang == collision_to_angle[col]`.

## 8. Allocation procedure

1. Use `numpy.random.default_rng(seed)` as the only source of randomness. Derive any sub-generators from it deterministically, and never use Python's `random` or the system time.
2. Build the image table (Section 3) and the claim table (Section 2).
3. Each image is used at most once. Each claim row is used at most `max_uses_per_claim_row` (2) times, and **a second use is allowed only under the reuse rules in Section 8a**.
4. Fill reasons from **scarcest pool first**: compute each reason's candidate row-uses and candidate images. Fill `eligible_fast_track` last but reserve for it: approvals, `scope_review` and the fast-track base of `photo_unusable` all draw on the same 303 eligible rows (606 uses), and together they need about 548. To protect that pool, take `angle_mismatch` cases from Major-damage rows first (`amount_inflated` must use Trivial or Minor rows, see Section 5). With the inflated cases, demand on this pool is about 578 of 606 uses. Rear-angle localized and moderate images (212) are the tightest image pool.
5. Within a reason, iterate candidates in a seeded shuffle and take a (row, image) pair when every constraint in Section 7 holds and the amount draw succeeds.
6. Then assign mild degradation (Section 6): per label, draw exactly `round(0.20 × n_non_severe)` cases.
7. If any quota cannot be met, **stop and report** which reason, how many were placed and which pool ran out. Never relax a rule or change the config to make it fit.

## 8a. Row reuse rules (added in revision 2.1)

The first build reused 499 claim rows, each twice with the same label, and left 499 rows unused. That produced near-duplicate cases and halved the effective sample. From revision 2.1:

1. **Row eligibility per reason** is defined by source fields only, in `config.row_eligibility`:
   - `severity`: the allowed `incident_severity` values;
   - `incident_type`: the allowed values;
   - `exclude_theft`;
   - `exclude_multi_vehicle_police_unknown` (excludes rows with `incident_type == "Multi-vehicle Collision"` and `police_report_available == "?"`);
   - `require_multi_vehicle_police_unknown` (the reverse);
   - `collision_known` (`collision_type != "?"`).
2. **Use unused rows first.** For every reason, a claim row may be used a second time only after every row eligible for that reason has been used at least once somewhere in the dataset. The only allowed exception is a row that cannot be paired with any remaining compatible image (for example, its collision angle has run out of images). The verifier allows at most `max_unused_eligible_rows_when_reusing` (10) unused eligible rows for any reason that contains a reused row.
3. **At least `min_unique_claim_rows` (660) distinct claim rows** across the dataset. The expected value is about 685: all 303 approval-pool rows, all 217 non-ambiguous major-damage rows, plus unique rows for total loss (50), theft (45) and liability (70).
4. **Vary the second use where you can.** When a row is used twice, prefer a different primary reason for the second use (for example, one `eligible_fast_track` case and one `scope_review` or `amount_inflated` case from the same claim). The approval pool cannot avoid many same-reason pairs; the verifier reports the share as a warning (`max_same_reason_share_in_reused_pairs`). It is not a hard failure.
5. Both uses of a row still go in the same split (Section 9).

## 9. Splits

- Train 60%, validation 20% and test 20% (600 / 200 / 200 cases, each ±2 points).
- **Group by `source_claim_row`:** both uses of a row go in the same split.
- Stratify so that each split's label shares are within ±3 points of the overall label shares. Also try to keep each reason represented in every split in proportion.
- Assign groups with a seeded, deterministic greedy fill toward the per-split, per-label targets.

## 10. Output files and schemas

Everything goes under `dataset/`:

```
dataset/
├── images/            <case_id>.jpg   (exactly n_cases files)
├── cases.jsonl        model inputs + label + split (one JSON object per line)
├── cases.csv          the same rows and columns as cases.jsonl
├── metadata.jsonl     provenance and design facts (never a model input)
├── build_report.json  Section 11
├── config_used.json   byte-identical copy of benchmark_spec/benchmark_config.json
└── DATA_CARD.md       short human description: sources, licences, policy, counts
```

**`case_id`:** `v2-0001` … `v2-1000`, in final row order. Order the rows by split (train, val, test), then by a seeded shuffle.

### `cases.jsonl` (model inputs). Exactly these keys, in this order:

| key | type | source |
|---|---|---|
| case_id | str | |
| image_path | str | `images/<case_id>.jpg` (relative to `dataset/`) |
| claim_description | str | `text_template` filled with `text_value_maps` (lowercase `incident_type` and `reported_severity`, e.g. "multi-vehicle collision", "minor damage"; authorities lowercased, NaN → "none") |
| claimed_repair_amount | int | Section 5 |
| policy_deductible | int | `policy_deductable` |
| policy_annual_premium | float | `policy_annual_premium` |
| insured_age | int | `age` |
| months_as_customer | int | `months_as_customer` |
| vehicle_year | int | `auto_year` |
| witnesses | int | `witnesses` |
| number_of_vehicles | int | `number_of_vehicles_involved` |
| decision_label | str | one of `labels` |
| split | str | train, val or test |

No other key may appear. Nothing in `claim_description` may contain an `auto_make` value, an `auto_model` value or a `forbidden_input_tokens` entry (case-insensitive).

### `metadata.jsonl`. Exactly these keys:

`case_id`, `source_claim_row` (int), `claim_use_index` (1 or 2), `cardd_file` (e.g. "000123.jpg"), `cardd_subset` (train2017, val2017 or test2017), `source_image_sha256`, `output_image_sha256`, `mask_area_fraction` (float, 6 dp), `n_instances`, `damage_types` (sorted list), `visible_extent`, `photo_angle`, `photo_quality`, `degradation_op` (none, blur, low_light, jpeg or corner_crop), `degradation_params` (object: e.g. `{"radius": 2.41}`, `{"factor": 0.62}`, `{"quality": 15}`, `{"keep_area_fraction": 0.18, "corner": "top_left"}`, or `{}`), `amount_basis` (int), `amount_inflation_factor` (float or null), `primary_reason`, `triggered_rules` (list in precedence order), `base_reason_if_clear` (for photo_unusable cases: the reason the case would have had with a clear photo; otherwise null), `source_fraud_reported`, `source_insured_sex`.

## 11. `build_report.json`

The report must contain:
- `dataset_version` and `seed`;
- the source SHA-256s actually read;
- Python and library versions;
- image pool sizes per extent and angle;
- per-reason counts (requested and placed);
- per-label, per-split counts;
- mild and severe op counts;
- `sha256` of `cases.jsonl`, `metadata.jsonl` and `cases.csv`;
- `images_sha256`: the SHA-256 of the newline-joined, sorted list of `"<file name> <sha256>"` lines;
- `built_at` (a UTC timestamp; the only non-deterministic field);
- `warnings` (a list).

## 12. Acceptance checks

Run the verifier from the repository root:

```bash
python benchmark_spec/verify_benchmark.py
```

It exits 0 only when every hard check passes. It recomputes everything independently from the sources (extent, angle, labels, amounts, text, splits, hashes), so passing it is the definition of done. Also rebuild into a temporary directory and confirm that the hashes in `build_report.json` match, which proves determinism.

## 13. Worked examples

1. **Approve.** Row with Minor Damage, Rear Collision, police "NO", single vehicle, deductible 1000. The image is moderate, rear angle and clear. The amount is 5000 × exp(N(0, 0.35)) = 4,370 (within [2,500, 10,000], ≥ 1,200 and ≤ 10,000). No rule fires and the extent is compatible, so the reason is `eligible_fast_track` and the label is Auto-Approve.
2. **Over-claim audit.** Major Damage, Front Collision, police "YES". The image is localized, front angle. The amount is normal around 12,000. Rule 4 fires, and rule 6 does not, because 12,000 / 12,000 ≤ 2.5. Label Reject_Fraud_Audit with triggered rules `["severity_overclaim"]`.
3. **Unusable photo.** It takes Example 1's attributes with a severe corner crop (f = 0.18). Rule 1 fires, so the label is Escalate_Human with `base_reason_if_clear = "eligible_fast_track"`.
4. **Wrong (and why).** A Minor-damage parked-car claim with an extensive photo and a mild blur, labelled Auto-Approve. This is wrong: rule 7 fires, so the label must be Escalate_Human (`scope_review`). Mild blur never matters.
