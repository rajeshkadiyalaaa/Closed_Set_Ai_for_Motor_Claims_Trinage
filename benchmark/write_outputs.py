"""Write model records, provenance, images, and the build report."""

from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
import platform
from shutil import copyfile

import numpy
import openpyxl
import pandas
import PIL

from allocate import validate_case
from degrade import write_image
from policy import amount_basis
from sources import sha256_file


HASHED_RECORDS = ("cases.jsonl", "metadata.jsonl", "cases.csv")


def render_description(config, row):
    maps = config["text_value_maps"]
    authorities = row["authorities_contacted"]
    return config["text_template"].format(
        incident_type=row["incident_type"].lower(),
        collision_type=maps["collision_type"][row["collision_type"]],
        reported_severity=row["incident_severity"].lower(),
        police_report=maps["police_report"][row["police_report_available"]],
        authorities=maps["authorities_missing"] if pandas.isna(authorities) else authorities.lower(),
        property_damage=maps["property_damage"][row["property_damage"]],
    )


def case_record(config, case, row, case_id, split, label):
    record = {
        "case_id": case_id,
        "image_path": f"images/{case_id}.jpg",
        "claim_description": render_description(config, row),
    }
    for key, source in config["numeric_input_fields"].items():
        if source == "generated":
            record[key] = case.amount
        else:
            cast = float if key == "policy_annual_premium" else int
            record[key] = cast(row[source])
    record["decision_label"] = label
    record["split"] = split
    return record


def provenance(config, case, row, case_id, destination, reserves, rng):
    op, params = write_image(config, case, row, destination, reserves, rng)
    image = case.image
    rules = validate_case(config, row, case)
    return {
        "case_id": case_id,
        "source_claim_row": case.claim_index,
        "claim_use_index": case.claim_use_index,
        "cardd_file": image.path.name,
        "cardd_subset": image.path.parent.name,
        "source_image_sha256": sha256_file(image.path),
        "output_image_sha256": sha256_file(destination),
        "mask_area_fraction": round(image.area, 6),
        "n_instances": image.n_instances,
        "damage_types": image.damage_types,
        "visible_extent": image.extent,
        "photo_angle": image.angle,
        "photo_quality": case.quality,
        "degradation_op": op,
        "degradation_params": params,
        "amount_basis": amount_basis(config, row),
        "amount_inflation_factor": case.inflation_factor,
        "primary_reason": case.reason,
        "triggered_rules": rules,
        "base_reason_if_clear": case.base_reason,
        "source_fraud_reported": row["fraud_reported"],
        "source_insured_sex": row["insured_sex"],
    }


def build_report(config, out, source_hashes, pool_sizes, records, metadata):
    labels = config["labels"]
    splits = config["splits"]["fractions"]
    reason_targets = config["reason_targets"]
    reasons = Counter(row["primary_reason"] for row in metadata)
    label_counts = Counter(row["decision_label"] for row in records)
    split_counts = Counter(row["split"] for row in records)
    split_labels = Counter((row["split"], row["decision_label"]) for row in records)
    split_reasons = Counter(
        (record["split"], facts["primary_reason"]) for record, facts in zip(records, metadata)
    )
    op_counts = Counter((facts["photo_quality"], facts["degradation_op"]) for facts in metadata)
    fingerprints = sorted(
        f"{facts['case_id']}.jpg {facts['output_image_sha256']}" for facts in metadata
    )
    return {
        "dataset_version": config["dataset_version"],
        "seed": config["seed"],
        "source_sha256": source_hashes,
        "versions": {
            "python": platform.python_version(),
            "numpy": numpy.__version__,
            "pandas": pandas.__version__,
            "Pillow": PIL.__version__,
            "openpyxl": openpyxl.__version__,
        },
        "image_pool_sizes": pool_sizes,
        "reason_counts": {
            reason: {"requested": target, "placed": reasons[reason]}
            for reason, target in reason_targets.items()
        },
        "label_counts": {label: label_counts[label] for label in labels},
        "split_counts": {split: split_counts[split] for split in splits},
        "label_counts_by_split": {
            split: {label: split_labels[split, label] for label in labels} for split in splits
        },
        "reason_counts_by_split": {
            split: {reason: split_reasons[split, reason] for reason in reason_targets}
            for split in splits
        },
        "degradation_op_counts": {
            quality: {op: op_counts[quality, op] for op in config["degradation"][f"{quality}_ops"]}
            for quality in ("mild", "severe")
        },
        "sha256": {name: sha256_file(out / name) for name in HASHED_RECORDS},
        "images_sha256": hashlib.sha256("\n".join(fingerprints).encode("utf-8")).hexdigest(),
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "warnings": [],
    }


def data_card(report):
    lines = [
        "# Version 2 claim-gating dataset",
        "",
        f"Version {report['dataset_version']} uses seed {report['seed']}. Each case pairs a CarDD photo "
        "with a row from the Kaggle Auto Insurance Claims dataset and a generated repair amount.",
        "These constructed pairs support research on first-party motor-claim routing.",
        "",
        "CarDD images are subject to a licence that forbids redistribution. The licence for the local "
        "Kaggle copy is unverified. Keep the raw and built data out of version control.",
        "",
        "The published policy routes each case to fast-track approval, fraud audit, or human review. "
        "It uses photo quality, damage extent and angle, reported incident details, and the claimed "
        "repair amount and deductible. The policy assigns the supervised target `decision_label`. "
        "Use only the designated text, numeric, and image features for prediction. "
        "Provenance and construction attributes are recorded in `metadata.jsonl`.",
        "",
        "## Split and label counts",
        "",
        "| Split | Auto-Approve | Reject_Fraud_Audit | Escalate_Human | Total |",
        "|---|---:|---:|---:|---:|",
    ]
    for split, count in report["split_counts"].items():
        values = report["label_counts_by_split"][split].values()
        lines.append("| " + " | ".join(map(str, (split, *values, count))) + " |")
    totals = report["label_counts"].values()
    lines.append("| " + " | ".join(map(str, ("Total", *totals, sum(totals)))) + " |")
    lines.extend(("", "## Primary reasons", "", "| Reason | Cases |", "|---|---:|"))
    for reason, counts in report["reason_counts"].items():
        lines.append(f"| `{reason}` | {counts['placed']} |")
    return "\n".join(lines) + "\n"


def write_outputs(config, config_path, out, claims, ordered_cases, source_hashes, pool_sizes, reserves, rng):
    (out / "images").mkdir(parents=True)
    records, metadata = [], []
    for position, (split, case) in enumerate(ordered_cases, 1):
        case_id = f"v2-{position:04d}"
        row = claims[case.claim_index]
        label = config["reason_to_label"][case.reason]
        record = case_record(config, case, row, case_id, split, label)
        records.append(record)
        metadata.append(provenance(
            config, case, row, case_id, out / record["image_path"], reserves, rng
        ))

    for filename, rows in (("cases.jsonl", records), ("metadata.jsonl", metadata)):
        with (out / filename).open("w", encoding="utf-8", newline="\n") as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
    with (out / "cases.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)

    copyfile(config_path, out / "config_used.json")
    report = build_report(config, out, source_hashes, pool_sizes, records, metadata)
    (out / "build_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (out / "DATA_CARD.md").write_text(data_card(report), encoding="utf-8")
