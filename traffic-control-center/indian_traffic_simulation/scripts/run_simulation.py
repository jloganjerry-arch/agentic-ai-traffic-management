"""Command-line entry point to run Module 1 Indian traffic simulations."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from scenario_loader import list_available_networks, list_available_scenarios  # noqa: E402
from simulation_manager import SimulationManager, SimulationRunConfig  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Module 1: Run configurable Indian urban intersection SUMO simulation."
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available network layouts and scenario profiles and exit.",
    )
    parser.add_argument(
        "--network",
        choices=list_available_networks(),
        default="four_lane",
        help="Road network configuration (default: four_lane).",
    )
    parser.add_argument(
        "--scenario",
        choices=list_available_scenarios(),
        default="morning_peak",
        help="Traffic demand profile JSON (default: morning_peak).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed override (defaults to scenario JSON default_seed).",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=None,
        help="Simulation duration in seconds (defaults to scenario JSON duration_s).",
    )
    mode_grp = parser.add_mutually_exclusive_group()
    mode_grp.add_argument("--gui", action="store_true", help="Launch SUMO in GUI visualization mode.")
    mode_grp.add_argument("--cli", action="store_true", help="Run SUMO in headless CLI mode (default).")
    parser.add_argument("--ns-green", type=int, default=None, help="Override NS green phase seconds.")
    parser.add_argument("--ew-green", type=int, default=None, help="Override EW green phase seconds.")
    parser.add_argument("--yellow", type=int, default=None, help="Override yellow clearance seconds.")
    parser.add_argument("--all-red", type=int, default=None, help="Override ALL_RED clearance seconds.")
    parser.add_argument("--delay-ms", type=int, default=0, help="GUI step delay in milliseconds.")
    parser.add_argument(
        "--screenshots",
        type=str,
        default="",
        help="Comma-separated simulation times (s) to capture SUMO-GUI screenshots (only with --gui).",
    )
    parser.add_argument("--run-label", type=str, default=None, help="Optional custom run directory name.")
    args = parser.parse_args()

    if args.list:
        print("Available networks:", list_available_networks())
        print("Available scenarios:", list_available_scenarios())
        return 0

    shot_steps = [int(s.strip()) for s in args.screenshots.split(",") if s.strip()] if args.screenshots else []

    cfg = SimulationRunConfig(
        network_id=args.network,
        scenario_id=args.scenario,
        seed=args.seed,
        duration_s=args.duration,
        gui=bool(args.gui),
        ns_green_s=args.ns_green,
        ew_green_s=args.ew_green,
        yellow_s=args.yellow,
        all_red_s=args.all_red,
        step_delay_ms=args.delay_ms,
        screenshot_steps=shot_steps,
        run_label=args.run_label,
    )
    manager = SimulationManager(cfg)
    summary = manager.run()
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
