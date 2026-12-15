"""Deterministic paired SUMO scenario route generator for Stage 4 evaluation.

Generates standard DEFAULT_PASSENGER vehicle routes on `config/junction_4way_sem5.net.xml`
for three scenarios:
  - balanced:   uniform 4-arm arrival demand (~2,400 veh over 0-3600s, period=1.5s)
  - unequal:    asymmetric corridor demand (~2,400 veh, 75% NS major arterial / 25% EW cross street)
  - peak_surge: time-varying surge wave (~2,600 veh with intense 900-2100s rush surge)

Uses strictly standard passenger vehicles (no Semester 6 mixed classes) and preserves
Stage 1 routes (`routes/routes_4way_sem5.rou.xml`) completely unmodified.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import random
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple


NET_FILE = Path(r"C:\Traffic Project\config\junction_4way_sem5.net.xml")
ROUTES_DIR = Path(r"C:\Traffic Project\experiments\routes")
TRIPS_TMP_DIR = Path(r"C:\Traffic Project\experiments\routes\_trips_tmp")
DUAROUTER_BIN = Path(r"C:\Program Files (x86)\Eclipse\Sumo\bin\duarouter.exe")
SUMO_TOOLS_DIR = Path(r"C:\Program Files (x86)\Eclipse\Sumo\tools")

VALID_DESTINATIONS: Dict[str, List[str]] = {
    "N_in": ["S_out", "W_out", "E_out"],
    "S_in": ["N_out", "E_out", "W_out"],
    "E_in": ["W_out", "N_out", "S_out"],
    "W_in": ["E_out", "S_out", "N_out"],
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _weighted_choice(rng: random.Random, weights: Dict[str, float]) -> str:
    keys = list(weights.keys())
    vals = [weights[k] for k in keys]
    return rng.choices(keys, weights=vals, k=1)[0]


def _write_trips_and_route(
    scenario_id: str,
    seed: int,
    departures: List[Tuple[float, Dict[str, float]]],
    out_route_path: Path,
) -> Path:
    rng = random.Random(seed)
    TRIPS_TMP_DIR.mkdir(parents=True, exist_ok=True)
    out_route_path.parent.mkdir(parents=True, exist_ok=True)
    trips_path = TRIPS_TMP_DIR / f"{scenario_id}_seed{seed}.trips.xml"

    lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<routes>"]
    for idx, (depart_t, arm_weights) in enumerate(sorted(departures, key=lambda x: x[0])):
        src = _weighted_choice(rng, arm_weights)
        dst = rng.choice(VALID_DESTINATIONS[src])
        lines.append(
            f'    <trip id="{scenario_id}_{seed}_{idx}" depart="{depart_t:.2f}" '
            f'from="{src}" to="{dst}" departLane="best" departSpeed="max"/>'
        )
    lines.append("</routes>")
    trips_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    cmd = [
        str(DUAROUTER_BIN),
        "--net-file",
        str(NET_FILE),
        "--route-files",
        str(trips_path),
        "--output-file",
        str(out_route_path),
        "--seed",
        str(seed),
        "--no-step-log",
        "true",
        "--no-warnings",
        "true",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"duarouter failed for {scenario_id} seed={seed}:\n{res.stderr}")
    return out_route_path


def generate_scenario_route(scenario_id: str, seed: int, force: bool = False) -> Path:
    """Generates a deterministic standard passenger-car .rou.xml file for (scenario_id, seed)."""
    out_route_path = ROUTES_DIR / f"{scenario_id}_seed{seed}.rou.xml"
    if out_route_path.exists() and not force:
        return out_route_path

    if scenario_id == "balanced":
        # Generate using SUMO randomTrips + duarouter (matches Stage 1 period=1.5, min-distance=250)
        TRIPS_TMP_DIR.mkdir(parents=True, exist_ok=True)
        out_route_path.parent.mkdir(parents=True, exist_ok=True)
        trips_tmp = TRIPS_TMP_DIR / f"balanced_seed{seed}.trips.xml"
        cmd = [
            sys.executable,
            str(SUMO_TOOLS_DIR / "randomTrips.py"),
            "-n",
            str(NET_FILE),
            "-o",
            str(trips_tmp),
            "-r",
            str(out_route_path),
            "--seed",
            str(seed),
            "--begin",
            "0",
            "--end",
            "3600",
            "--period",
            "1.5",
            "--min-distance",
            "250",
            "--validate",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            raise RuntimeError(f"randomTrips failed for balanced seed={seed}:\n{res.stderr}")
        return out_route_path

    if scenario_id == "unequal":
        # 2,400 vehicles over 0-3600s; 75% NS (37.5% N, 37.5% S) vs 25% EW (12.5% E, 12.5% W)
        arm_weights = {"N_in": 0.375, "S_in": 0.375, "E_in": 0.125, "W_in": 0.125}
        departures = [(i * 1.5, arm_weights) for i in range(2400)]
        return _write_trips_and_route(scenario_id, seed, departures, out_route_path)

    if scenario_id == "peak_surge":
        # Non-stationary demand (~2,600 veh): warmup (0-900s), surge (900-2100s), recovery (2100-3600s)
        departures: List[Tuple[float, Dict[str, float]]] = []
        warmup_w = {"N_in": 0.25, "S_in": 0.25, "E_in": 0.25, "W_in": 0.25}
        surge_w = {"N_in": 0.35, "S_in": 0.30, "E_in": 0.20, "W_in": 0.15}
        recovery_w = {"N_in": 0.25, "S_in": 0.25, "E_in": 0.25, "W_in": 0.25}

        for i in range(450):
            departures.append((i * 2.0, warmup_w))  # 0..898s (0.5 veh/s)
        for i in range(1500):
            departures.append((900.0 + i * 0.8, surge_w))  # 900..2099.2s (1.25 veh/s)
        for i in range(650):
            departures.append((2100.0 + i * (1500.0 / 650.0), recovery_w))  # 2100..3597.7s (~0.433 veh/s)
        return _write_trips_and_route(scenario_id, seed, departures, out_route_path)

    raise ValueError(f"Unsupported scenario_id: {scenario_id}")


def ensure_routes(scenarios: List[str], seeds: List[int], force: bool = False) -> Dict[Tuple[str, int], Path]:
    generated: Dict[Tuple[str, int], Path] = {}
    for sc in scenarios:
        for sd in seeds:
            route_path = generate_scenario_route(sc, sd, force=force)
            generated[(sc, sd)] = route_path
            print(f"Prepared route: {sc} seed={sd} -> {route_path.name} (sha256={sha256_file(route_path)[:12]})")
    return generated


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate paired Stage 4 SUMO scenario routes.")
    parser.add_argument("--scenarios", nargs="+", default=["balanced", "unequal", "peak_surge"])
    parser.add_argument("--seeds", nargs="+", type=int, default=[42, 43])
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    ensure_routes(args.scenarios, args.seeds, force=args.force)
