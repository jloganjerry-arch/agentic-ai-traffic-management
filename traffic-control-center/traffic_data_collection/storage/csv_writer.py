"""Structured CSV export and master dataset builder for Module 2."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd


def compute_sha256(file_path: Path) -> str:
    h = hashlib.sha256()
    with file_path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_dataframe_csv(rows: List[Dict[str, Any]], columns: List[str], out_path: Path) -> pd.DataFrame:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows, columns=columns)
    df.to_csv(out_path, index=False, encoding="utf-8")
    return df


def build_combined_master_csv(csv_paths: List[Path], columns: List[str], master_path: Path) -> pd.DataFrame:
    """Concatenate individual simulation CSVs into a combined master CSV without altering source files."""
    if not csv_paths:
        raise ValueError("No simulation CSV paths provided to combine")
    frames = [pd.read_csv(p) for p in sorted(csv_paths)]
    combined = pd.concat(frames, ignore_index=True)[columns]
    master_path.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(master_path, index=False, encoding="utf-8")
    return combined
