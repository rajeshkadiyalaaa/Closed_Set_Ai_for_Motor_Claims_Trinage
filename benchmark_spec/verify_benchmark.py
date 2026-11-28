#!/usr/bin/env python3
"""Independent verifier for the claim-triage benchmark.

Recomputes every design fact from the raw sources (Kaggle CSV, CarDD COCO annotations,
image_info.xlsx) and checks the built dataset against benchmark_config.json and
benchmark_spec.md. It shares no code with the builder on purpose.

Usage (from the repository root):
    python benchmark_spec/verify_benchmark.py [--dataset dataset] [--root .] [--skip-image-checks]

Paths in the frozen config start with "Version_2/" (the folder name when the config was frozen);
they are resolved against --root, which defaults to the repository root.

Exit code 0 = every hard check passed. Writes <dataset>/verification_report.json.
"""
import argparse
import collections
import csv
import hashlib
import io
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFilter

SPEC_DIR = Path(__file__).resolve().parent
CANON_CONFIG = SPEC_DIR / "benchmark_config.json"


def at(root, rel):
    """Resolve a path from the frozen config (which starts with Version_2/) against the repository root."""
    return root / str(rel).removeprefix("Version_2/")
CASE_KEYS = ["case_id", "image_path", "claim_description", "claimed_repair_amount", "policy_deductible",
             "policy_annual_premium", "insured_age", "months_as_customer", "vehicle_year", "witnesses",
             "number_of_vehicles", "decision_label", "split"]
META_KEYS = ["case_id", "source_claim_row", "claim_use_index", "cardd_file", "cardd_subset", "source_image_sha256",
             "output_image_sha256", "mask_area_fraction", "n_instances", "damage_types", "visible_extent",
             "photo_angle", "photo_quality", "degradation_op", "degradation_params", "amount_basis",
             "amount_inflation_factor", "primary_reason", "triggered_rules", "base_reason_if_clear",
             "source_fraud_reported", "source_insured_sex"]
TRIGGER_RULES = ["photo_unusable", "theft_unverifiable", "total_loss_valuation", "severity_overclaim",
                 "angle_mismatch", "amount_inflated", "scope_review", "liability_unclear"]


class Checker:
    def __init__(self):
        self.results = []

    def check(self, name, ok, detail="", hard=True):
        self.results.append({"check": name, "status": "PASS" if ok else ("FAIL" if hard else "WARN"),
                             "detail": detail})
        return ok

    def failures(self):
        return [r for r in self.results if r["status"] == "FAIL"]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


# ---------------------------------------------------------------- independent re-implementation of the spec
def image_table(cfg, root):
    coco = at(root, cfg["paths"]["cardd_coco_dir"])
    info = pd.read_excel(at(root, cfg["paths"]["image_info_xlsx"])).set_index("file_name")
    table = {}
    for subset in ("train2017", "val2017", "test2017"):
        d = json.loads((coco / "annotations" / f"instances_{subset}.json").read_text())
        cats = {c["id"]: c["name"] for c in d["categories"]}
        by = collections.defaultdict(list)
        for a in d["annotations"]:
            by[a["image_id"]].append(a)
        for im in d["images"]:
            table[im["file_name"]] = {"subset": subset, "w": im["width"], "h": im["height"],
                                      "anns": by[im["id"]], "cats": cats,
                                      "angle": str(info.loc[im["file_name"], "shooting angle"]).strip()}
    return table


def mask_facts(entry):
    canvas = Image.new("1", (entry["w"], entry["h"]), 0)
    draw = ImageDraw.Draw(canvas)
    for a in entry["anns"]:
        seg = a["segmentation"]
        if isinstance(seg, list):
            for poly in seg:
                if len(poly) >= 6:
                    draw.polygon(poly, fill=1)
    area = float(np.asarray(canvas).mean())
    types = sorted({entry["cats"][a["category_id"]] for a in entry["anns"]})
    return area, len(entry["anns"]), types


def extent_bucket(area, n, types, ec):
    t = set(types)
    if t <= set(ec["surface_types"]) and area <= ec["localized_max_area"] and n <= ec["localized_max_instances"]:
        return "localized"
    if (t & set(ec["structural_types"]) and area >= ec["extensive_min_area_with_structural_type"]) \
            or area >= ec["extensive_min_area"]:
        return "extensive"
    if ec["moderate_min_area"] <= area <= ec["moderate_max_area"]:
        return "moderate"
    return "ambiguous"


def triggered(cfg, row, ext, ang, q, amt):
    sev, it, col, pol = row["incident_severity"], row["incident_type"], row["collision_type"], row["police_report_available"]
    ref = cfg["amounts"]["median_by_extent"][cfg["reference_extent_by_severity"][sev]]
    want = cfg["collision_to_angle"].get(col)
    fired = {
        "photo_unusable": q == "severe",
        "theft_unverifiable": it == "Vehicle Theft",
        "total_loss_valuation": sev == "Total Loss",
        "severity_overclaim": sev == "Major Damage" and ext == "localized",
        "angle_mismatch": want is not None and want != ang,
        "amount_inflated": amt / ref > cfg["amounts"]["inflation_detect_ratio"],
        "scope_review": sev in ("Trivial Damage", "Minor Damage") and ext == "extensive",
        "liability_unclear": it == "Multi-vehicle Collision" and pol == "?",
    }
    return [r for r in cfg["rule_precedence"] if fired.get(r)]


def primary_reason(cfg, row, ext, ang, q, amt):
    trig = triggered(cfg, row, ext, ang, q, amt)
    if trig:
        return trig[0], trig
    a = cfg["amounts"]
    sev = row["incident_severity"]
    ok = (sev in ("Trivial Damage", "Minor Damage") and ext in cfg["severity_compatible_extent"][sev]
          and amt <= a["fast_track_limit"] and amt >= int(row["policy_deductable"]) + a["min_margin_over_deductible"])
    return ("eligible_fast_track" if ok else "appraisal_required"), trig


def render_text(cfg, row):
    m = cfg["text_value_maps"]
    auth = row["authorities_contacted"]
    auth = m["authorities_missing"] if (auth is None or (isinstance(auth, float) and math.isnan(auth))) else str(auth).lower()
    return cfg["text_template"].format(
        incident_type=str(row["incident_type"]).lower(),
        collision_type=m["collision_type"][row["collision_type"]],
        reported_severity=str(row["incident_severity"]).lower(),
        police_report=m["police_report"][row["police_report_available"]],
        authorities=auth,
        property_damage=m["property_damage"][row["property_damage"]])


def edge_var(img):
    return float(np.asarray(img.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.float64).var())


def mean_luma(img):
    return float(np.asarray(img.convert("L"), dtype=np.float64).mean())


# ---------------------------------------------------------------- main verification
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(SPEC_DIR.parent))
    ap.add_argument("--dataset", default=None)
    ap.add_argument("--skip-image-checks", action="store_true", help="skip per-image degradation checks (faster)")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    cfg = json.loads(CANON_CONFIG.read_text())
    ds = Path(args.dataset).resolve() if args.dataset else at(root, cfg["paths"]["output_dir"])
    C = Checker()

    # 1. sources untouched
    for rel, want in cfg["source_sha256"].items():
        p = at(root, rel)
        C.check(f"source unchanged: {rel}", p.exists() and sha256_file(p) == want,
                "missing" if not p.exists() else "sha256 differs from the frozen value")

    # 2. required files and frozen config
    for name in ("cases.jsonl", "cases.csv", "metadata.jsonl", "build_report.json", "config_used.json", "DATA_CARD.md"):
        C.check(f"file exists: {name}", (ds / name).exists())
    if C.failures():
        return finish(C, ds)
    C.check("config_used.json is byte-identical to the frozen config",
            (ds / "config_used.json").read_bytes() == CANON_CONFIG.read_bytes())

    cases = read_jsonl(ds / "cases.jsonl")
    meta = read_jsonl(ds / "metadata.jsonl")
    report = json.loads((ds / "build_report.json").read_text())
    claims = pd.read_csv(at(root, cfg["paths"]["claims_csv"]))

    # 3. schemas
    C.check("cases.jsonl: exact keys in order on every row", all(list(c.keys()) == CASE_KEYS for c in cases),
            f"expected {CASE_KEYS}")
    C.check("metadata.jsonl: exact key set on every row", all(set(m.keys()) == set(META_KEYS) for m in meta))
    n = cfg["size"]["n_cases"]
    C.check("number of cases", len(cases) == n == len(meta), f"cases={len(cases)} metadata={len(meta)} target={n}")
    ids = [c["case_id"] for c in cases]
    C.check("case_id unique and formatted v2-0001..", len(set(ids)) == len(ids) and
            ids == [f"v2-{i:04d}" for i in range(1, len(ids) + 1)])
    C.check("metadata rows align with cases (same case_id order)", [m["case_id"] for m in meta] == ids)
    with open(ds / "cases.csv", newline="") as f:
        csv_rows = list(csv.DictReader(f))
    C.check("cases.csv has the same rows and columns as cases.jsonl",
            len(csv_rows) == len(cases) and (not csv_rows or list(csv_rows[0].keys()) == CASE_KEYS)
            and all(str(c[k]) == r[k] for c, r in zip(cases, csv_rows) for k in ("case_id", "decision_label", "split",
                                                                                 "claim_description")))
    types_ok = all(isinstance(c["claimed_repair_amount"], int) and isinstance(c["policy_deductible"], int)
                   and isinstance(c["policy_annual_premium"], (int, float)) and isinstance(c["witnesses"], int)
                   for c in cases)
    C.check("numeric input types", types_ok)
    C.check("labels valid", all(c["decision_label"] in cfg["labels"] for c in cases))
    C.check("splits valid", all(c["split"] in cfg["splits"]["fractions"] for c in cases))

    # 4. per-case recomputation
    imgs = image_table(cfg, root)
    ec = cfg["extent"]
    errs = collections.defaultdict(list)
    makes = set(claims["auto_make"].astype(str).str.lower()) | set(claims["auto_model"].astype(str).str.lower())
    forbidden = [t.lower() for t in cfg["forbidden_input_tokens"]]
    single = 0
    e1_fast = 0
    for c, m in zip(cases, meta):
        cid = c["case_id"]
        r = int(m["source_claim_row"])
        if not 0 <= r < len(claims):
            errs["source row out of range"].append(cid)
            continue
        row = claims.iloc[r]
        # inputs copied verbatim
        for out_key, src_key in cfg["numeric_input_fields"].items():
            if src_key == "generated":
                continue
            if not np.isclose(float(c[out_key]), float(row[src_key])):
                errs[f"input {out_key} != source {src_key}"].append(cid)
        if c["claim_description"] != render_text(cfg, row):
            errs["claim_description != spec template"].append(cid)
        low = c["claim_description"].lower()
        if any(tok in low for tok in forbidden) or any(f" {mk} " in f" {low} " for mk in makes if len(mk) > 2):
            errs["forbidden token or make/model in text"].append(cid)
        # image facts
        e = imgs.get(m["cardd_file"])
        if e is None:
            errs["cardd_file not in CarDD"].append(cid)
            continue
        if e["subset"] != m["cardd_subset"]:
            errs["cardd_subset wrong"].append(cid)
        area, nn, types = mask_facts(e)
        ext = extent_bucket(area, nn, types, ec)
        if abs(area - float(m["mask_area_fraction"])) > ec["area_tolerance_for_verification"]:
            errs["mask_area_fraction differs from recomputation"].append(cid)
        if ext != m["visible_extent"]:
            errs["visible_extent differs from recomputation"].append(cid)
        if ext == "ambiguous":
            errs["ambiguous image used"].append(cid)
        if sorted(m["damage_types"]) != types or int(m["n_instances"]) != nn:
            errs["damage_types / n_instances wrong"].append(cid)
        ang = e["angle"]
        if ang != m["photo_angle"]:
            errs["photo_angle differs from image_info.xlsx"].append(cid)
        if ang not in cfg["photo_angles_allowed"]:
            errs["disallowed photo angle (inside)"].append(cid)
        # amount
        amt = int(c["claimed_repair_amount"])
        a = cfg["amounts"]
        basis = a["median_by_extent"][cfg["reference_extent_by_severity"][row["incident_severity"]]]
        if int(m["amount_basis"]) != basis:
            errs["amount_basis != reference median of reported severity"].append(cid)
        if amt % a["round_to"]:
            errs["amount not rounded to 10"].append(cid)
        if amt < int(row["policy_deductable"]) + a["min_margin_over_deductible"]:
            errs["amount below deductible + margin"].append(cid)
        f = m["amount_inflation_factor"]
        if f is None:
            lo, hi = a["normal_clip_ratio"]
            if not (lo * basis - a["round_to"] <= amt <= hi * basis + a["round_to"]):
                errs["normal amount outside clip range"].append(cid)
        else:
            lo, hi = a["inflation_factor_range"]
            if not (lo - 1e-9 <= float(f) <= hi + 1e-9) or abs(amt - round(basis * float(f) / a["round_to"]) * a["round_to"]) > a["round_to"]:
                errs["inflated amount inconsistent with factor"].append(cid)
        # label
        q = m["photo_quality"]
        reason, trig = primary_reason(cfg, row, ext, ang, q, amt)
        if reason != m["primary_reason"]:
            errs["primary_reason differs from policy recomputation"].append(f"{cid}:{m['primary_reason']}->{reason}")
        if trig != list(m["triggered_rules"]):
            errs["triggered_rules differ from recomputation"].append(cid)
        if c["decision_label"] != cfg["reason_to_label"][reason]:
            errs["decision_label differs from policy recomputation"].append(cid)
        if len(trig) == (1 if reason in TRIGGER_RULES else 0):
            single += 1
        # quality / degradation bookkeeping
        op = m["degradation_op"]
        if q == "clear" and op != "none":
            errs["clear photo with a degradation op"].append(cid)
        if q == "mild" and op not in cfg["degradation"]["mild_ops"]:
            errs["mild photo with invalid op"].append(cid)
        if q == "severe" and op not in cfg["degradation"]["severe_ops"]:
            errs["severe photo with invalid op"].append(cid)
        if (q == "severe") != (reason == "photo_unusable"):
            errs["severe quality must coincide exactly with photo_unusable"].append(cid)
        if reason == "photo_unusable":
            base, _ = primary_reason(cfg, row, ext, ang, "clear", amt)
            if base != m["base_reason_if_clear"] or base not in ("eligible_fast_track", "appraisal_required"):
                errs["photo_unusable base must be fast-track or appraisal and match base_reason_if_clear"].append(cid)
            e1_fast += base == "eligible_fast_track"
        elif m["base_reason_if_clear"] is not None:
            errs["base_reason_if_clear must be null unless photo_unusable"].append(cid)
        for key, src in (("source_fraud_reported", "fraud_reported"), ("source_insured_sex", "insured_sex")):
            if m[key] != row[src]:
                errs[f"{key} != source"].append(cid)
    for k, v in sorted(errs.items()):
        C.check(f"per-case: {k}", False, f"{len(v)} cases, e.g. {v[:5]}")
    C.check("per-case recomputation (all fields)", not errs, f"{sum(map(len, errs.values()))} issues")
    C.check("share of cases with exactly the intended trigger",
            single / max(1, len(cases)) >= cfg["min_share_single_trigger"], f"{single}/{len(cases)}")

    # 5. counts and quotas
    rc = collections.Counter(m["primary_reason"] for m in meta)
    for r, want in cfg["reason_targets"].items():
        C.check(f"reason quota: {r}", rc.get(r, 0) == want, f"{rc.get(r, 0)} / {want}")
    lc = collections.Counter(c["decision_label"] for c in cases)
    for lab, want in cfg["class_targets"].items():
        C.check(f"label count: {lab}", lc.get(lab, 0) == want, f"{lc.get(lab, 0)} / {want}")
    e1 = rc.get("photo_unusable", 0)
    C.check("photo_unusable cases with an otherwise fast-track base",
            e1 == 0 or e1_fast / e1 >= cfg["min_photo_unusable_otherwise_approvable"], f"{e1_fast}/{e1}")
    dg = cfg["degradation"]
    for lab in cfg["labels"]:
        rows = [m for c, m in zip(cases, meta) if c["decision_label"] == lab and m["photo_quality"] != "severe"]
        share = sum(m["photo_quality"] == "mild" for m in rows) / max(1, len(rows))
        C.check(f"mild share within label {lab}", abs(share - dg["mild_share_per_label"]) <= dg["mild_share_tolerance"],
                f"{share:.3f}")
    for qual, ops in (("mild", dg["mild_ops"]), ("severe", dg["severe_ops"])):
        sel = [m["degradation_op"] for m in meta if m["photo_quality"] == qual]
        for op in ops:
            s = sel.count(op) / max(1, len(sel))
            C.check(f"{qual} op share: {op}", abs(s - 1 / len(ops)) <= dg["op_share_tolerance"], f"{s:.2f}", hard=False)

    # 6. uniqueness and splits
    files = [m["cardd_file"] for m in meta]
    C.check("each CarDD image used at most once", len(set(files)) == len(files))
    uses = collections.Counter(m["source_claim_row"] for m in meta)
    C.check("claim row used at most max_uses_per_claim_row", max(uses.values()) <= cfg["size"]["max_uses_per_claim_row"])
    idx = collections.defaultdict(list)
    for m in meta:
        idx[m["source_claim_row"]].append(m["claim_use_index"])
    C.check("claim_use_index is 1..k per row", all(sorted(v) == list(range(1, len(v) + 1)) for v in idx.values()))
    # 6a. row reuse rules (spec section 8a, v2.1)
    sz = cfg["size"]
    C.check("distinct claim rows >= min_unique_claim_rows", len(uses) >= sz["min_unique_claim_rows"],
            f"{len(uses)} distinct rows")
    mvu = (claims["incident_type"] == "Multi-vehicle Collision") & (claims["police_report_available"] == "?")

    def eligible_rows(rule):
        ok = pd.Series(True, index=claims.index)
        if "severity" in rule:
            ok &= claims["incident_severity"].isin(rule["severity"])
        if "incident_type" in rule:
            ok &= claims["incident_type"].isin(rule["incident_type"])
        if rule.get("exclude_theft"):
            ok &= claims["incident_type"] != "Vehicle Theft"
        if rule.get("exclude_multi_vehicle_police_unknown"):
            ok &= ~mvu
        if rule.get("require_multi_vehicle_police_unknown"):
            ok &= mvu
        if rule.get("collision_known"):
            ok &= claims["collision_type"] != "?"
        return set(claims.index[ok])

    elig = {r: eligible_rows(rule) for r, rule in cfg["row_eligibility"].items()}
    bad_elig = [m["case_id"] for m in meta if int(m["source_claim_row"]) not in elig[m["primary_reason"]]]
    C.check("every case's claim row is eligible for its reason (row_eligibility)", not bad_elig,
            f"{len(bad_elig)} e.g. {bad_elig[:5]}")
    used_all = set(uses)
    for r in cfg["row_eligibility"]:
        reused_here = [m for m in meta if m["primary_reason"] == r and uses[m["source_claim_row"]] > 1]
        if reused_here:
            unused = len(elig[r] - used_all)
            C.check(f"reuse only after eligible rows exhausted: {r}", unused <= sz["max_unused_eligible_rows_when_reusing"],
                    f"{len(reused_here)} reused-row cases while {unused} eligible rows unused")
    reasons_by_row = collections.defaultdict(list)
    for m in meta:
        reasons_by_row[m["source_claim_row"]].append(m["primary_reason"])
    pairs = [v for v in reasons_by_row.values() if len(v) == 2]
    same = sum(v[0] == v[1] for v in pairs) / max(1, len(pairs))
    C.check("reused pairs: share with the same reason", same <= cfg["shortcut_warn"]["max_same_reason_share_in_reused_pairs"],
            f"{same:.2f} of {len(pairs)} pairs", hard=False)
    infl = [c["claimed_repair_amount"] for c, m in zip(cases, meta) if m["primary_reason"] == "amount_inflated"]
    rest = [c["claimed_repair_amount"] for c, m in zip(cases, meta) if m["primary_reason"] != "amount_inflated"]
    g = cfg["amount_shortcut_guard"]
    if infl and rest:
        C.check("amount alone does not reveal inflated cases (inflated max <= other max)",
                (not g["inflated_max_must_not_exceed_noninflated_max"]) or max(infl) <= max(rest),
                f"inflated max {max(infl)}, other max {max(rest)}")
        over = sum(a >= min(infl) for a in rest)
        C.check("amount overlap: non-inflated cases at or above the smallest inflated amount",
                over >= g["min_noninflated_at_or_above_min_inflated"], f"{over} cases")

    split_of = {c["case_id"]: c["split"] for c in cases}
    groups = collections.defaultdict(set)
    for m in meta:
        groups[m["source_claim_row"]].add(split_of[m["case_id"]])
    C.check("no claim row spans two splits", all(len(s) == 1 for s in groups.values()))
    sp = cfg["splits"]
    overall = {lab: lc[lab] / len(cases) for lab in cfg["labels"]}
    for s, frac in sp["fractions"].items():
        rows = [c for c in cases if c["split"] == s]
        C.check(f"split size: {s}", abs(len(rows) / len(cases) - frac) <= sp["size_tolerance"], f"{len(rows)}")
        for lab in cfg["labels"]:
            share = sum(c["decision_label"] == lab for c in rows) / max(1, len(rows))
            C.check(f"label share in {s}: {lab}", abs(share - overall[lab]) <= sp["label_share_tolerance"], f"{share:.3f}")
    order = {"train": 0, "val": 1, "test": 2}
    C.check("rows ordered train, val, test", [order[c["split"]] for c in cases] == sorted(order[c["split"]] for c in cases))

    # 7. images and hashes
    img_dir = ds / "images"
    present = sorted(p.name for p in img_dir.glob("*.jpg")) if img_dir.exists() else []
    C.check("images/ holds exactly one JPEG per case", present == sorted(f"{i}.jpg" for i in ids))
    coco = at(root, cfg["paths"]["cardd_coco_dir"])
    bad_hash, bad_src, bad_deg = [], [], []
    lines = []
    for c, m in zip(cases, meta):
        out = ds / c["image_path"]
        if c["image_path"] != f"images/{c['case_id']}.jpg" or not out.exists():
            bad_hash.append(c["case_id"])
            continue
        h = sha256_file(out)
        lines.append(f"{out.name} {h}")
        if h != m["output_image_sha256"]:
            bad_hash.append(c["case_id"])
        src = coco / m["cardd_subset"] / m["cardd_file"]
        sh = sha256_file(src)
        if sh != m["source_image_sha256"]:
            bad_src.append(c["case_id"])
        if m["photo_quality"] == "clear" and h != sh:
            bad_deg.append(f"{c['case_id']}: clear image is not a byte copy")
        if args.skip_image_checks or m["photo_quality"] == "clear":
            continue
        a_img, b_img = Image.open(src).convert("RGB"), Image.open(out).convert("RGB")
        op, prm = m["degradation_op"], m["degradation_params"]
        try:
            if op == "corner_crop":
                f = float(prm["keep_area_fraction"])
                ew, eh = round(a_img.width * math.sqrt(f)), round(a_img.height * math.sqrt(f))
                if abs(b_img.width - ew) > 2 or abs(b_img.height - eh) > 2 or prm["corner"] not in dg["severe_ops"]["corner_crop"]["corners"]:
                    bad_deg.append(f"{c['case_id']}: crop size")
            else:
                if b_img.size != a_img.size:
                    bad_deg.append(f"{c['case_id']}: size changed for {op}")
                elif op == "low_light":
                    ratio = mean_luma(b_img) / max(1e-6, mean_luma(a_img))
                    if abs(ratio - float(prm["factor"])) > 0.06:
                        bad_deg.append(f"{c['case_id']}: brightness ratio {ratio:.2f} vs factor {prm['factor']}")
                elif op == "blur":
                    ratio = edge_var(b_img) / max(1e-6, edge_var(a_img))
                    limit = 0.6 if m["photo_quality"] == "mild" else 0.1
                    if ratio > limit:
                        bad_deg.append(f"{c['case_id']}: blur too weak (edge-variance ratio {ratio:.2f})")
                elif op == "jpeg":
                    if h == sh:
                        bad_deg.append(f"{c['case_id']}: jpeg op left image unchanged")
            rng_key = {"blur": "radius", "low_light": "factor", "jpeg": "quality", "corner_crop": "keep_area_fraction"}[op]
            lo, hi = (dg["mild_ops"] if m["photo_quality"] == "mild" else dg["severe_ops"])[op][rng_key]
            if not (lo - 1e-9 <= float(prm[rng_key]) <= hi + 1e-9):
                bad_deg.append(f"{c['case_id']}: {op} parameter outside range")
        except Exception as exc:  # noqa: BLE001 - report, never crash
            bad_deg.append(f"{c['case_id']}: {exc!r}")
    C.check("output image sha256 matches metadata", not bad_hash, f"{len(bad_hash)} e.g. {bad_hash[:5]}")
    C.check("source image sha256 matches CarDD file", not bad_src, f"{len(bad_src)} e.g. {bad_src[:5]}")
    C.check("degradations match recorded op and parameters", not bad_deg, f"{len(bad_deg)} e.g. {bad_deg[:5]}")
    for name in ("cases.jsonl", "metadata.jsonl", "cases.csv"):
        C.check(f"build_report sha256 matches {name}", report.get("sha256", {}).get(name) == sha256_file(ds / name))
    C.check("build_report images_sha256 matches images",
            report.get("images_sha256") == hashlib.sha256("\n".join(sorted(lines)).encode()).hexdigest())
    C.check("build_report seed and version", report.get("seed") == cfg["seed"] and
            report.get("dataset_version") == cfg["dataset_version"])

    # 8. shortcut diagnostics (warnings, reported in the paper)
    df = pd.DataFrame([{**{"label": c["decision_label"]}, **{k: claims.iloc[int(m["source_claim_row"])][k]
                        for k in ("incident_type", "collision_type", "incident_severity", "police_report_available",
                                  "authorities_contacted", "property_damage")}, "q": m["photo_quality"]}
                       for c, m in zip(cases, meta)]).fillna("none")
    shortcut = {}
    for col in ("incident_type", "collision_type", "incident_severity", "police_report_available",
                "authorities_contacted", "property_damage"):
        acc = df.groupby(col)["label"].agg(lambda s: s.value_counts().iloc[0]).sum() / len(df)
        shortcut[col] = round(float(acc), 3)
        C.check(f"single-field shortcut: {col}", acc <= cfg["shortcut_warn"]["single_field_majority_accuracy"],
                f"majority-rule accuracy {acc:.3f}", hard=False)
    e_clear = (df[df.q == "clear"].label == "Escalate_Human").mean()
    e_mild = (df[df.q == "mild"].label == "Escalate_Human").mean()
    C.check("mild degradation does not predict escalation", abs(e_mild - e_clear) <= cfg["shortcut_warn"]["mild_vs_clear_escalation_rate_gap"],
            f"P(E|mild)={e_mild:.3f} P(E|clear)={e_clear:.3f}", hard=False)
    return finish(C, ds, {"shortcut_majority_accuracy": shortcut,
                          "reason_counts": dict(rc), "label_counts": dict(lc)})


def finish(C, ds, extra=None):
    fails = C.failures()
    warns = [r for r in C.results if r["status"] == "WARN"]
    out = {"passed": not fails, "n_checks": len(C.results), "n_fail": len(fails), "n_warn": len(warns),
           "results": C.results, **(extra or {})}
    try:
        (ds / "verification_report.json").write_text(json.dumps(out, indent=2, default=str))
    except OSError:
        pass
    for r in C.results:
        if r["status"] != "PASS":
            print(f"[{r['status']}] {r['check']}: {r['detail']}")
    print(f"\n{len(C.results)} checks: {len(C.results) - len(fails) - len(warns)} pass, "
          f"{len(warns)} warn, {len(fails)} fail -> {'PASSED' if not fails else 'FAILED'}")
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
