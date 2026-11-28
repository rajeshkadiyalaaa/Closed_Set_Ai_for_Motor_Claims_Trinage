"""Build the frozen claim-triage benchmark from the local source data.

Run from the repository root:  python benchmark/build_benchmark.py --config benchmark_spec/benchmark_config.json --out dataset
"""

import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

from allocate import allocate
from degrade import assign_mild, reserve_photos
from image_facts import load_images
from paths import FROZEN_CONFIG
from sources import load_claims, verify_sources
from splits import assign_splits
from write_outputs import write_outputs



def build(config_path, out):
    frozen_bytes = FROZEN_CONFIG.read_bytes()
    if config_path.read_bytes() != frozen_bytes:
        raise RuntimeError("The supplied config differs from the frozen config.")
    config = json.loads(frozen_bytes)
    source_hashes = verify_sources(config)
    if out.exists():
        previous_config = out / "config_used.json"
        old = json.loads(previous_config.read_bytes()) if previous_config.is_file() else {}
        if (
            old.get("source_sha256") != config["source_sha256"]
            or old.get("paths") != config["paths"]
            or not (out / "build_report.json").is_file()
        ):
            raise RuntimeError(f"Refusing to replace {out} because it is not a dataset built from this config.")

    rng = np.random.default_rng(config["seed"])
    claims = load_claims(config)
    images, pool_sizes = load_images(config)
    cases = allocate(config, claims, images, rng)
    if len(cases) != config["size"]["n_cases"]:
        raise RuntimeError(f"Built {len(cases)} cases, expected {config['size']['n_cases']}.")
    assign_mild(config, cases, rng)
    ordered = assign_splits(config, cases, rng)
    reserves = reserve_photos(cases, images, rng.spawn(1)[0])

    out.parent.mkdir(parents=True, exist_ok=True)
    # Keep licensed intermediate files outside the repository.
    with TemporaryDirectory(prefix="benchmark-build-") as work:
        stage = Path(work) / "new"
        previous = Path(work) / "previous"
        write_outputs(
            config, config_path, stage, claims, ordered, source_hashes, pool_sizes, reserves, rng
        )
        if out.exists():
            out.rename(previous)
        try:
            stage.rename(out)
        except OSError:
            if previous.exists():
                previous.rename(out)
            raise
    return len(cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        count = build(args.config, args.out.resolve())
    except (RuntimeError, OSError) as error:
        print(f"Build stopped: {error}", file=sys.stderr)
        return 1
    print(f"Built {count} cases in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
