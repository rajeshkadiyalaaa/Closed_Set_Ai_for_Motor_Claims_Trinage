"""Shared paths, data loading and request content for the experiments."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parent.parent        # repository root
EXP = REPO / "experiments"
DATA = REPO / "dataset"
RESULTS = EXP / "results"
CACHE = EXP / "cache"
FIGS = EXP / "figures"
CONFIG = json.loads((REPO / "benchmark_spec/benchmark_config.json").read_text())
def data_path(config_path):
    """Resolve a path from the frozen config (written as Version_2/...) inside this repository."""
    return REPO / str(config_path).removeprefix("Version_2/")


LABELS = ["Auto-Approve", "Reject_Fraud_Audit", "Escalate_Human"]
SEED = 42


def api_key():
    """Read the Gemini key from $GEMINI_API_KEY, geminiapi.txt in the repository root or its parent folder (git-ignored)."""
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"].strip()
    for p in (REPO / "geminiapi.txt", REPO.parent / "geminiapi.txt"):
        if p.exists():
            return p.read_text().strip()
    raise RuntimeError("No Gemini API key found")


def load_cases():
    cases = pd.read_json(DATA / "cases.jsonl", lines=True)
    meta = pd.read_json(DATA / "metadata.jsonl", lines=True)
    df = cases.merge(meta, on="case_id", validate="one_to_one")
    df["y"] = df["decision_label"].map(LABELS.index)
    df["group"] = df["source_claim_row"]
    return df


def numbers_block(row):
    return "\n".join([
        f"Claimed repair amount (USD): {int(row['claimed_repair_amount']):,}",
        f"Policy deductible (USD): {int(row['policy_deductible']):,}",
        f"Annual policy premium (USD): {float(row['policy_annual_premium']):,.2f}",
        f"Policyholder age (years): {int(row['insured_age'])}",
        f"Months as customer: {int(row['months_as_customer'])}",
        f"Vehicle model year: {int(row['vehicle_year'])}",
        f"Witnesses: {int(row['witnesses'])}",
        f"Vehicles involved: {int(row['number_of_vehicles'])}",
    ])


def cost_matrix_cost(y, g, c_fa=10.0, c_fr=4.0, c_h=1.0):
    """Misrouting cost (0 when correct): wrong approval c_fa, wrong audit c_fr, unnecessary escalation c_h."""
    y, g = np.asarray(y), np.asarray(g)
    c = np.zeros(len(y))
    wrong = y != g
    c[wrong & (g == 0)] = c_fa
    c[wrong & (g == 1)] = c_fr
    c[wrong & (g == 2)] = c_h
    return c


def handling_cost(y, g, c_fa, h, c_wa=4.0):
    """Insurer handling model: approve costs c_fa if wrong; audit costs 2h (+c_wa if the claim was approvable);
    escalation costs h. Escalating every claim costs exactly h per claim."""
    y, g = np.asarray(y), np.asarray(g)
    c = np.zeros(len(y))
    c[(g == 0) & (y != 0)] = c_fa
    c[g == 1] = 2 * h
    c[(g == 1) & (y == 0)] += c_wa
    c[g == 2] = h
    return c
