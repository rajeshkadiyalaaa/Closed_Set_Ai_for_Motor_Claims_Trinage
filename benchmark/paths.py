"""Locate files named in the frozen config.

The frozen config gives paths relative to the folder that held this project as `Version_2/`
(for example `Version_2/Orginal_Datasets/insurance_claims.csv`). The config is hashed and must not
change, so its paths are resolved here against the repository root instead.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FROZEN_CONFIG = REPO / "benchmark_spec" / "benchmark_config.json"


def repo_path(config_path):
    """Map a path from the frozen config to a location inside this repository."""
    return REPO / str(config_path).removeprefix("Version_2/")
