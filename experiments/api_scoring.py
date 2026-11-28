"""Score dataset cases with Gemini Decision 1 (closed-set) or Gemini 3.8 Flash (generative VLM).

Raw responses are cached per case under experiments/cache/<tag>/ (git-ignored) so that re-analysis never
re-bills. Parsed features are written to experiments/results/scores_<tag>.jsonl.

Examples
  python api_scoring.py --system decision --qset policy --tag d1_policy --workers 4
  python api_scoring.py --system decision --qset policy --drop image --tag d1_policy_noimage --workers 4
  python api_scoring.py --system decision --qset policy --image-source clear_source --cases mild_and_unusable --tag d1_policy_clearcf
  python api_scoring.py --system vlm --qset policy --tag vlm_policy --workers 4
"""
import argparse
import base64
import json
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from common import CACHE, CONFIG, DATA, EXP, RESULTS, api_key, data_path, load_cases, numbers_block

QSETS = json.loads((EXP / "question_sets.json").read_text())
DECISION_URL = "https://generativelanguage.googleapis.com/v1beta/decisions"
DECISION_MODEL = "gemini-decision-1"
VLM_MODEL = "gemini-3.8-flash"
ROUTES = ["auto_approve", "fraud_audit", "escalate_human"]


def image_bytes(row, source):
    if source == "clear_source":
        p = data_path(CONFIG["paths"]["cardd_coco_dir"]) / row["cardd_subset"] / row["cardd_file"]
    else:
        p = DATA / row["image_path"]
    return p.read_bytes()


def claim_text(row, drop):
    parts = []
    if drop != "text":
        parts.append("Claim description: " + row["claim_description"])
    if drop != "numbers":
        parts.append("Claim figures:\n" + numbers_block(row))
    return "\n\n".join(parts)


def post(url, body, key, retries=6):
    data = json.dumps(body).encode()
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data, method="POST",
                                     headers={"x-goog-api-key": key, "Content-Type": "application/json"})
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r), time.perf_counter() - t0
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:400]
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(5 * 2 ** attempt)
                continue
            raise RuntimeError(f"HTTP {e.code}: {detail}") from None
        except (urllib.error.URLError, TimeoutError):
            if attempt < retries - 1:
                time.sleep(5 * 2 ** attempt)
                continue
            raise


# ---------------------------------------------------------------- Decision 1
def decision_body(row, qset, drop, source):
    q = QSETS[qset]
    blocks = [{"type": "text", "text": q["instruction"] + "\n"}]
    if drop != "image":
        blocks.append({"type": "image", "data": base64.b64encode(image_bytes(row, source)).decode(),
                       "mime_type": "image/jpeg", "resolution": "medium"})
    text = claim_text(row, drop)
    if text:
        blocks.append({"type": "text", "text": text})
    return {"model": DECISION_MODEL, "input": blocks, "questions": q["questions"]}


def parse_decision(resp, qset):
    ans = resp["answers"]
    out = {}
    for k, spec in QSETS[qset]["questions"].items():
        if spec["type"] == "choice":
            probs = ans[k]["probabilities"]
            for r in ROUTES:
                out[f"{k}:{r}"] = float(probs.get(r, 0.0))
            out[f"{k}:choice"] = ans[k].get("choice")
        else:
            out[k] = float(ans[k]["noul"])
    u = resp.get("usage", {})
    out["_input_tokens"] = u.get("total_input_tokens")
    out["_output_tokens"] = u.get("total_output_tokens", 0)
    return out


# ---------------------------------------------------------------- Generative VLM
def vlm_body(row, qset, drop, source):
    q = QSETS[qset]
    lines = [q["instruction"], "", claim_text(row, drop), "", "Questions:"]
    props, req = {}, []
    for k, spec in q["questions"].items():
        if spec["type"] == "choice":
            opts = "; ".join(f"{r}: {spec['criteria'][r]}" for r in ROUTES)
            lines.append(f"- {k}: {spec['instructions']} Give a probability for each option ({opts}). The three probabilities must sum to 1.")
            props[k] = {"type": "OBJECT", "properties": {r: {"type": "NUMBER"} for r in ROUTES}, "required": ROUTES}
        else:
            lines.append(f"- {k}: {spec['instructions']} Give the probability (0 to 1) that the answer is yes.")
            props[k] = {"type": "NUMBER"}
        req.append(k)
    parts = []
    if drop != "image":
        parts.append({"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(image_bytes(row, source)).decode()}})
    parts.append({"text": "\n".join(lines)})
    gen = {"responseMimeType": "application/json", "responseSchema": {"type": "OBJECT", "properties": props, "required": req},
           "temperature": 0, "mediaResolution": "MEDIA_RESOLUTION_MEDIUM", "thinkingConfig": {"thinkingBudget": 0}}
    return {"contents": [{"role": "user", "parts": parts}], "generationConfig": gen}


def parse_vlm(resp, qset):
    text = "".join(p.get("text", "") for p in resp["candidates"][0]["content"]["parts"])
    js = json.loads(text)
    out = {}
    for k, spec in QSETS[qset]["questions"].items():
        if spec["type"] == "choice":
            vals = [max(0.0, float(js[k].get(r, 0.0))) for r in ROUTES]
            s = sum(vals) or 1.0
            for r, v in zip(ROUTES, vals):
                out[f"{k}:{r}"] = v / s
            out[f"{k}:choice"] = ROUTES[max(range(3), key=lambda i: vals[i])]
        else:
            out[k] = min(1.0, max(0.0, float(js[k])))
    u = resp.get("usageMetadata", {})
    out["_input_tokens"] = u.get("promptTokenCount")
    out["_output_tokens"] = u.get("candidatesTokenCount", 0)
    out["_thinking_tokens"] = u.get("thoughtsTokenCount", 0)
    out["_model_version"] = resp.get("modelVersion")
    return out


# ---------------------------------------------------------------- run
def select_cases(df, which):
    if which == "all":
        return df
    if which == "test":
        return df[df.split == "test"]
    if which == "mild_and_unusable":
        return df[(df.photo_quality == "mild") | (df.primary_reason == "photo_unusable")]
    if which == "timing100":
        return df[df.split == "test"].head(100)
    raise ValueError(which)


def score_one(row, a, key, cache_dir):
    f = cache_dir / f"{row['case_id']}.json"
    if f.exists():
        return json.loads(f.read_text())
    if a.system == "decision":
        resp, lat = post(DECISION_URL, decision_body(row, a.qset, a.drop, a.image_source), key)
    else:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{VLM_MODEL}:generateContent"
        resp, lat = post(url, vlm_body(row, a.qset, a.drop, a.image_source), key)
    rec = {"case_id": row["case_id"], "latency_s": lat, "workers": a.workers,
           "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"), "response": resp}
    f.write_text(json.dumps(rec))
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", choices=["decision", "vlm"], required=True)
    ap.add_argument("--qset", choices=["policy", "generic"], default="policy")
    ap.add_argument("--drop", choices=["none", "image", "text", "numbers"], default="none")
    ap.add_argument("--image-source", choices=["dataset", "clear_source"], default="dataset")
    ap.add_argument("--cases", default="all")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    key = api_key()
    df = select_cases(load_cases(), a.cases)
    if a.limit:
        df = df.head(a.limit)
    cache_dir = CACHE / a.tag
    cache_dir.mkdir(parents=True, exist_ok=True)
    rows = [r for _, r in df.iterrows()]
    failures = []

    def work(row):
        try:
            return score_one(row, a, key, cache_dir)
        except Exception as e:  # noqa: BLE001
            failures.append((row["case_id"], str(e)[:200]))
            return None

    with ThreadPoolExecutor(a.workers) as ex:
        recs = list(ex.map(work, rows))
    parse = parse_decision if a.system == "decision" else parse_vlm
    out, bad = [], []
    for row, rec in zip(rows, recs):
        if rec is None:
            continue
        try:
            feats = parse(rec["response"], a.qset)
        except Exception as e:  # noqa: BLE001
            bad.append((row["case_id"], repr(e)[:200]))
            continue
        out.append({"case_id": row["case_id"], "latency_s": rec["latency_s"], "workers": rec.get("workers", a.workers), **feats})
    (RESULTS / f"scores_{a.tag}.jsonl").write_text("".join(json.dumps(o) + "\n" for o in out))
    meta = {"tag": a.tag, "system": a.system, "qset": a.qset, "drop": a.drop, "image_source": a.image_source,
            "cases": a.cases, "n_requested": len(rows), "n_scored": len(out), "call_failures": failures, "parse_failures": bad}
    (RESULTS / f"scores_{a.tag}.meta.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in meta.items()}))


if __name__ == "__main__":
    main()
