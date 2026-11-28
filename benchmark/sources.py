"""Read and validate the frozen source files."""

import hashlib
from pathlib import Path

import pandas as pd

from paths import repo_path


def sha256_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_sources(config):
    hashes = {}
    for name, expected in config["source_sha256"].items():
        path = repo_path(name)
        if not path.is_file():
            raise RuntimeError(f"Missing source file {path}")
        actual = sha256_file(path)
        if actual != expected:
            raise RuntimeError(f"Source checksum mismatch for {path}. Expected {expected}, got {actual}.")
        hashes[name] = actual
    return hashes


def load_claims(config):
    return pd.read_csv(repo_path(config["paths"]["claims_csv"])).to_dict("records")
