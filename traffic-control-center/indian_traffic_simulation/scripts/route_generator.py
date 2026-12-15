"""Deterministic heterogeneous Indian traffic route and .sumocfg generator."""

from __future__ import annotations

import argparse
import os
import random
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from scenario_loader import (  # noqa: E402
    GUI_SETTINGS_PATH,
    MODULE_DIR,
    VEHICLE_ADD_PATH,
    NetworkConfig,
    ScenarioConfig,
    list_available_networks,
    list_available_scenarios,
    load_network_config,
    load_scenario_config,
)


ROUTES_DIR = MODULE_DIR / "routes"
TRIPS_TMP_DIR = ROUTES_DIR / "_trips_tmp"
CONFIGS_DIR = MODULE_DIR / "configs"

# Left-hand traffic turning target map (consistent with --lefthand true netconvert)
LEFT_HAND_TURNS: Dict[str, Dict[str, str]] = {
    "N_in": {"left": "E_out", "straight": "S_out", "right": "W_out"},
    "S_in": {"left": "W_out", "straight": "N_out", "right": "E_out"},
    "E_in": {"left": "S_out", "straight": "W_out", "right": "N_out"},
    "W_in": {"left": "N_out", "straight": "E_out", "right": "S_out"},
}


def _weighted_choice(rng: random.Random, weights: Dict[str, float]) -> str:
    keys = list(weights.keys())
    vals = [weights[k] for k in keys]
    return rng.choices(keys, weights=vals, k=1)[0]


def generate_routes_for_config(
    net_cfg: NetworkConfig,
    sc_cfg: ScenarioConfig,
    seed: int,
    duration_override_s: int | None = None,
    force: bool = True,
) -> Path:
    """Generate a validated SUMO .rou.xml file for (network, scenario, seed)."""
    ROUTES_DIR.mkdir(parents=True, exist_ok=True)
    TRIPS_TMP_DIR.mkdir(parents=True, exist_ok=True)

    duration_s = duration_override_s if duration_override_s is not None else sc_cfg.duration_s
    stem = f"{net_cfg.network_id}_{sc_cfg.scenario_id}_seed{seed}"
    trips_path = TRIPS_TMP_DIR / f"{stem}.trips.xml"
    out_rou_path = ROUTES_DIR / f"{stem}.rou.xml"

    if out_rou_path.exists() and not force:
        return out_rou_path

    rng = random.Random(seed)
    trips: List[Tuple[float, str, str, str, str, str]] = []
    veh_idx = 0

    for window in sc_cfg.demand_windows:
        w_start = float(window["start_s"])
        w_end = min(float(window["end_s"]), float(duration_s) - 1.0)
        if w_end <= w_start:
            continue
        scaled_rate_per_s = (
            float(window["base_arrival_rate_veh_per_h"]) * net_cfg.capacity_scale_factor / 3600.0
        )
        mean_headway = 1.0 / max(scaled_rate_per_s, 1e-6)

        t = w_start
        while t < w_end:
            # Slight stochasticity in arrival inter-arrival times (~uniform jitter around headway)
            dt = mean_headway * rng.uniform(0.65, 1.35)
            t += dt
            if t >= w_end:
                break
            src = _weighted_choice(rng, window["approach_weights"])
            turn_dir = _weighted_choice(rng, sc_cfg.turning_proportions)
            dst = LEFT_HAND_TURNS[src][turn_dir]
            vtype = _weighted_choice(rng, sc_cfg.vehicle_composition)
            if abs(sc_cfg.desired_speed_scale - 1.0) > 1e-4:
                spd_val = max(0.65, min(1.30, sc_cfg.desired_speed_scale * rng.uniform(0.90, 1.10)))
                spd_mult = f"{spd_val:.3f}"
            else:
                spd_mult = ""
            trips.append((t, f"{stem}_{veh_idx}", vtype, src, dst, spd_mult))
            veh_idx += 1

    # Add scheduled emergency vehicle events within simulation duration
    for ev in sc_cfg.emergency_events:
        dep_t = float(ev["depart_s"])
        if dep_t < float(duration_s):
            trips.append(
                (
                    dep_t,
                    f"{stem}_{ev['id']}",
                    str(ev["vtype"]),
                    str(ev["from"]),
                    str(ev["to"]),
                    "",
                )
            )

    trips.sort(key=lambda item: item[0])

    # Include vTypes in trips file only via additional-files for duarouter
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<routes>"]
    for dep_t, vid, vtype, src, dst, spd_mult in trips:
        sf_attr = f' speedFactor="{spd_mult}"' if spd_mult else ""
        lines.append(
            f'    <trip id="{vid}" type="{vtype}" depart="{dep_t:.2f}" '
            f'from="{src}" to="{dst}" departLane="best" departSpeed="max"{sf_attr}/>'
        )
    lines.append("</routes>")
    trips_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Note: duarouter writes vTypes directly into .rou.xml when read from --additional-files
    cmd = [
        "duarouter",
        "--net-file", str(net_cfg.net_file),
        "--additional-files", str(VEHICLE_ADD_PATH),
        "--route-files", str(trips_path),
        "--output-file", str(out_rou_path),
        "--seed", str(seed),
        "--begin", "0",
        "--end", str(duration_s),
        "--no-step-log", "true",
        "--no-warnings", "true",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"duarouter failed for {stem}:\n{res.stderr}\n{res.stdout}")

    # Strip any duplicate vType definitions from .rou.xml so additional-files remains single source of truth
    _dedup_vtypes_in_route(out_rou_path)
    return out_rou_path


def _dedup_vtypes_in_route(rou_path: Path) -> None:
    """Keep routes cleanly referencing indian_vehicles.add.xml without duplicating vType nodes."""
    tree = ET.parse(rou_path)
    root = tree.getroot()
    vtypes = list(root.findall("vType"))
    if vtypes:
        for vt in vtypes:
            root.remove(vt)
        tree.write(rou_path, encoding="utf-8", xml_declaration=True)


def write_sumocfg(
    net_cfg: NetworkConfig,
    sc_cfg: ScenarioConfig,
    rou_path: Path,
    cfg_out_path: Path | None = None,
    duration_s: int | None = None,
) -> Path:
    """Write a standalone .sumocfg file usable directly by sumo, sumo-gui, or TraCI."""
    CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
    if cfg_out_path is None:
        cfg_out_path = CONFIGS_DIR / f"{net_cfg.network_id}_{sc_cfg.scenario_id}.sumocfg"
    end_s = duration_s if duration_s is not None else sc_cfg.duration_s

    rel_net = os.path.relpath(net_cfg.net_file, cfg_out_path.parent).replace("\\", "/")
    rel_rou = os.path.relpath(rou_path, cfg_out_path.parent).replace("\\", "/")
    rel_add = os.path.relpath(VEHICLE_ADD_PATH, cfg_out_path.parent).replace("\\", "/")
    rel_gui = os.path.relpath(GUI_SETTINGS_PATH, cfg_out_path.parent).replace("\\", "/")

    xml_text = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<configuration>",
        "    <input>",
        f'        <net-file value="{rel_net}"/>',
        f'        <route-files value="{rel_rou}"/>',
        f'        <additional-files value="{rel_add}"/>',
        f'        <gui-settings-file value="{rel_gui}"/>',
        "    </input>",
        "    <time>",
        '        <begin value="0"/>',
        f'        <end value="{end_s}"/>',
        '        <step-length value="1.0"/>',
        "    </time>",
        "    <processing>",
        '        <collision.action value="warn"/>',
        '        <collision.check-junctions value="true"/>',
        '        <time-to-teleport value="300"/>',
        "    </processing>",
        "</configuration>",
    ]) + "\n"
    cfg_out_path.write_text(xml_text, encoding="utf-8")
    return cfg_out_path


def generate_all_presets(seed: int | None = None) -> List[Tuple[str, str, Path, Path]]:
    outputs = []
    for net_id in list_available_networks():
        net_cfg = load_network_config(net_id)
        for sc_id in list_available_scenarios():
            sc_cfg = load_scenario_config(sc_id)
            use_seed = seed if seed is not None else sc_cfg.default_seed
            rou_path = generate_routes_for_config(net_cfg, sc_cfg, use_seed, force=True)
            cfg_path = write_sumocfg(net_cfg, sc_cfg, rou_path)
            outputs.append((net_id, sc_id, rou_path, cfg_path))
            print(f"[OK] {net_id} + {sc_id} (seed={use_seed}) -> {rou_path.name}, {cfg_path.name}")
    return outputs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate Indian traffic routes and SUMO configs.")
    parser.add_argument("--seed", type=int, default=None, help="Override scenario default random seed.")
    args = parser.parse_args()
    generate_all_presets(seed=args.seed)
