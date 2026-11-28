"""E10 efficiency: 100 test cases, Decision 1 and the VLM called alternately, one request at a time,
so both models share time-of-day and network conditions. Raw responses cached under cache/timing_*."""
import argparse
import json
import time

from api_scoring import score_one
from common import CACHE, RESULTS, api_key, load_cases


class A:  # minimal argument holder for score_one
    def __init__(self, system):
        self.system, self.qset, self.drop, self.image_source, self.workers = system, "policy", "none", "dataset", 1


def main():
    key = api_key()
    df = load_cases()
    rows = [r for _, r in df[df.split == "test"].head(100).iterrows()]
    out = []
    for i, row in enumerate(rows):
        order = ("decision", "vlm") if i % 2 == 0 else ("vlm", "decision")
        for system in order:
            d = CACHE / f"timing_{system}"
            d.mkdir(parents=True, exist_ok=True)
            rec = score_one(row, A(system), key, d)
            resp = rec["response"]
            if system == "decision":
                u = resp.get("usage", {})
                tok = {"input": u.get("total_input_tokens"), "output": 0, "thinking": 0}
            else:
                u = resp.get("usageMetadata", {})
                tok = {"input": u.get("promptTokenCount"), "output": u.get("candidatesTokenCount", 0),
                       "thinking": u.get("thoughtsTokenCount", 0)}
            out.append({"case_id": row["case_id"], "system": system, "latency_s": rec["latency_s"],
                        "timestamp": rec.get("timestamp"), **{f"tokens_{k}": v for k, v in tok.items()}})
        time.sleep(0.2)
    (RESULTS / "timing_interleaved.jsonl").write_text("".join(json.dumps(o) + "\n" for o in out))
    print("timing records", len(out))


if __name__ == "__main__":
    main()
