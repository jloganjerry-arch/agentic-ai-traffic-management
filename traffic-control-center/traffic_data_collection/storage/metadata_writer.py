"""Reproducibility metadata JSON writer for each simulation dataset run."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


def write_run_metadata(metadata: Dict[str, Any], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return out_path
