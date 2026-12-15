"""Configuration loader and schema validator for Module 1 scenarios and networks."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List


MODULE_DIR = Path(__file__).resolve().parent.parent
NETWORKS_CFG_PATH = MODULE_DIR / "configs" / "networks.json"
SCENARIOS_DIR = MODULE_DIR / "scenarios"
VEHICLE_CATALOG_PATH = MODULE_DIR / "vehicle_types" / "vehicle_catalog.json"
VEHICLE_ADD_PATH = MODULE_DIR / "vehicle_types" / "indian_vehicles.add.xml"
GUI_SETTINGS_PATH = MODULE_DIR / "configs" / "gui_settings.xml"


@dataclass(frozen=True)
class NetworkConfig:
    network_id: str
    label: str
    net_file: Path
    metadata_file: Path
    vehicle_lanes_per_direction: int
    capacity_scale_factor: float


@dataclass(frozen=True)
class ScenarioConfig:
    scenario_id: str
    display_name: str
    description: str
    duration_s: int
    default_seed: int
    desired_speed_scale: float
    signal_timing: Dict[str, int]
    vehicle_composition: Dict[str, float]
    turning_proportions: Dict[str, float]
    demand_windows: List[Dict[str, Any]]
    emergency_events: List[Dict[str, Any]]


def list_available_networks() -> List[str]:
    data = json.loads(NETWORKS_CFG_PATH.read_text(encoding="utf-8"))
    return list(data["networks"].keys())


def list_available_scenarios() -> List[str]:
    return sorted(p.stem for p in SCENARIOS_DIR.glob("*.json"))


def load_vehicle_catalog() -> Dict[str, Any]:
    return json.loads(VEHICLE_CATALOG_PATH.read_text(encoding="utf-8"))


def load_network_config(network_id: str) -> NetworkConfig:
    data = json.loads(NETWORKS_CFG_PATH.read_text(encoding="utf-8"))["networks"]
    if network_id not in data:
        raise ValueError(f"Unknown network '{network_id}'. Valid options: {list(data.keys())}")
    entry = data[network_id]
    net_file = MODULE_DIR / entry["net_file"]
    meta_file = MODULE_DIR / entry["metadata_file"]
    if not net_file.exists():
        raise FileNotFoundError(f"Missing network XML: {net_file}. Run build_networks.py first.")
    return NetworkConfig(
        network_id=network_id,
        label=entry["label"],
        net_file=net_file,
        metadata_file=meta_file,
        vehicle_lanes_per_direction=int(entry["vehicle_lanes_per_direction"]),
        capacity_scale_factor=float(entry["capacity_scale_factor"]),
    )


def load_scenario_config(scenario_id: str) -> ScenarioConfig:
    sc_path = SCENARIOS_DIR / f"{scenario_id}.json"
    if not sc_path.exists():
        raise ValueError(
            f"Unknown scenario '{scenario_id}'. Valid options: {list_available_scenarios()}"
        )
    raw = json.loads(sc_path.read_text(encoding="utf-8"))

    comp_sum = sum(raw["vehicle_composition"].values())
    if abs(comp_sum - 1.0) > 1e-3:
        raise ValueError(f"Scenario {scenario_id} vehicle_composition sums to {comp_sum}, expected 1.0")

    turn_sum = sum(raw["turning_proportions"].values())
    if abs(turn_sum - 1.0) > 1e-3:
        raise ValueError(f"Scenario {scenario_id} turning_proportions sums to {turn_sum}, expected 1.0")

    for w in raw["demand_windows"]:
        arm_sum = sum(w["approach_weights"].values())
        if abs(arm_sum - 1.0) > 1e-3:
            raise ValueError(f"Window {w['name']} approach_weights sum to {arm_sum}, expected 1.0")

    return ScenarioConfig(
        scenario_id=raw["scenario_id"],
        display_name=raw["display_name"],
        description=raw["description"],
        duration_s=int(raw["duration_s"]),
        default_seed=int(raw["default_seed"]),
        desired_speed_scale=float(raw.get("desired_speed_scale", 1.0)),
        signal_timing={k: int(v) for k, v in raw["signal_timing"].items()},
        vehicle_composition={k: float(v) for k, v in raw["vehicle_composition"].items()},
        turning_proportions={k: float(v) for k, v in raw["turning_proportions"].items()},
        demand_windows=list(raw["demand_windows"]),
        emergency_events=list(raw.get("emergency_events", [])),
    )
