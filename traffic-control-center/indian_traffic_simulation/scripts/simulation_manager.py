"""SUMO + Python + TraCI Simulation Manager for Module 1 (Indian Traffic Environment)."""

from __future__ import annotations

import csv
import json
import logging
import os
import sys
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

SUMO_HOME = os.environ.get("SUMO_HOME", r"C:\Program Files (x86)\Eclipse\Sumo")
TOOLS_DIR = os.path.join(SUMO_HOME, "tools")
if os.path.isdir(TOOLS_DIR) and TOOLS_DIR not in sys.path:
    sys.path.append(TOOLS_DIR)

import traci  # noqa: E402

from route_generator import generate_routes_for_config, write_sumocfg  # noqa: E402
from scenario_loader import (  # noqa: E402
    MODULE_DIR,
    NetworkConfig,
    ScenarioConfig,
    load_network_config,
    load_scenario_config,
    load_vehicle_catalog,
)
from signal_controller import (  # noqa: E402
    BaseIntersectionSignalController,
    FixedTime6PhaseController,
    load_network_metadata,
)


LOGS_DIR = MODULE_DIR / "logs"
RESULTS_DIR = MODULE_DIR / "results"
INCOMING_EDGES = ("N_in", "S_in", "E_in", "W_in")


@dataclass
class SimulationRunConfig:
    network_id: str = "four_lane"
    scenario_id: str = "morning_peak"
    seed: Optional[int] = None
    duration_s: Optional[int] = None
    gui: bool = False
    ns_green_s: Optional[int] = None
    ew_green_s: Optional[int] = None
    yellow_s: Optional[int] = None
    all_red_s: Optional[int] = None
    regenerate_routes: bool = True
    step_delay_ms: int = 0
    screenshot_steps: List[int] = field(default_factory=list)
    screenshot_tag: Optional[str] = None
    run_label: Optional[str] = None


class SimulationManager:
    """Orchestrates SUMO startup, TraCI stepping, telemetry logging, and clean shutdown."""

    def __init__(
        self,
        config: SimulationRunConfig,
        signal_controller: Optional[BaseIntersectionSignalController] = None,
    ) -> None:
        self.cfg = config
        self.net_cfg: NetworkConfig = load_network_config(config.network_id)
        self.sc_cfg: ScenarioConfig = load_scenario_config(config.scenario_id)
        self.net_meta: Dict[str, Any] = load_network_metadata(self.net_cfg.metadata_file)
        self.veh_catalog: Dict[str, Any] = load_vehicle_catalog()

        self.seed: int = int(config.seed if config.seed is not None else self.sc_cfg.default_seed)
        self.duration_s: int = int(
            config.duration_s if config.duration_s is not None else self.sc_cfg.duration_s
        )
        self.run_id: str = config.run_label or (
            f"{self.net_cfg.network_id}__{self.sc_cfg.scenario_id}__seed{self.seed}__{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )

        # Configure signal controller (defaults to Scenario JSON fixed timing unless overridden)
        st = self.sc_cfg.signal_timing
        if signal_controller is not None:
            self.signal_controller = signal_controller
        else:
            self.signal_controller = FixedTime6PhaseController(
                ns_green_s=int(config.ns_green_s if config.ns_green_s is not None else st["ns_green_s"]),
                ew_green_s=int(config.ew_green_s if config.ew_green_s is not None else st["ew_green_s"]),
                yellow_s=int(config.yellow_s if config.yellow_s is not None else st["ns_yellow_s"]),
                all_red_s=int(config.all_red_s if config.all_red_s is not None else st["all_red_s"]),
            )

        self.run_results_dir: Path = RESULTS_DIR / self.run_id
        self.log_file: Path = LOGS_DIR / f"{self.run_id}.log"
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        lgr = logging.getLogger(f"indian_sim.{self.run_id}")
        lgr.setLevel(logging.INFO)
        lgr.propagate = False
        if not lgr.handlers:
            fh = logging.FileHandler(self.log_file, encoding="utf-8")
            fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
            lgr.addHandler(fh)
            sh = logging.StreamHandler(sys.stdout)
            sh.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
            lgr.addHandler(sh)
        return lgr

    def _category_of_vtype(self, vtype_id: str) -> str:
        for cat, types in self.veh_catalog["categories"].items():
            if vtype_id in types:
                return cat
        return "other"

    def run(self) -> Dict[str, Any]:
        self.run_results_dir.mkdir(parents=True, exist_ok=True)
        rou_path = generate_routes_for_config(
            self.net_cfg,
            self.sc_cfg,
            seed=self.seed,
            duration_override_s=self.duration_s,
            force=self.cfg.regenerate_routes,
        )
        run_cfg_path = write_sumocfg(
            self.net_cfg,
            self.sc_cfg,
            rou_path,
            cfg_out_path=self.run_results_dir / "run.sumocfg",
            duration_s=self.duration_s,
        )

        tripinfo_path = self.run_results_dir / "tripinfo.xml"
        summary_xml_path = self.run_results_dir / "summary.xml"
        error_log_path = self.run_results_dir / "sumo_errors.log"
        step_csv_path = self.run_results_dir / "step_telemetry.csv"
        tls_csv_path = self.run_results_dir / "tls_transitions.csv"
        run_summary_json_path = self.run_results_dir / "run_summary.json"
        screenshots_dir = RESULTS_DIR / "screenshots"

        sumo_binary = "sumo-gui" if self.cfg.gui else "sumo"
        sumo_cmd = [
            sumo_binary,
            "-c", str(run_cfg_path),
            "--seed", str(self.seed),
            "--tripinfo-output", str(tripinfo_path),
            "--summary-output", str(summary_xml_path),
            "--error-log", str(error_log_path),
            "--no-step-log", "true",
        ]
        if self.cfg.gui:
            sumo_cmd.extend(["--start", "--quit-on-end", "--window-size", "1280,840", "--window-pos", "40,40"])
            if self.cfg.step_delay_ms > 0:
                sumo_cmd.extend(["--delay", str(self.cfg.step_delay_ms)])

        self.logger.info(
            "Starting SUMO (%s): net=%s, scenario=%s, seed=%d, duration=%ds",
            sumo_binary,
            self.net_cfg.network_id,
            self.sc_cfg.scenario_id,
            self.seed,
            self.duration_s,
        )

        planned_route_vehicles = sum(
            1 for _ in ET.parse(rou_path).getroot().findall("vehicle")
        )

        total_departed = 0
        total_arrived = 0
        total_teleports = 0
        max_halting = 0
        max_active = 0
        seen_vtypes: Dict[str, int] = {}
        seen_categories: Dict[str, int] = {}
        captured_screenshots: List[str] = []
        traci_started = False
        t_wall_start = time.perf_counter()

        step_rows: List[Dict[str, Any]] = []
        try:
            traci.start(sumo_cmd)
            traci_started = True

            self.signal_controller.initialize(traci, "J_CENTER", self.net_meta)
            if self.cfg.gui:
                screenshots_dir.mkdir(parents=True, exist_ok=True)
                try:
                    traci.gui.setBoundary("View #0", 190.0, 190.0, 310.0, 310.0)
                except Exception as exc:
                    self.logger.warning("Could not adjust GUI camera: %s", exc)

            screenshot_set = set(self.cfg.screenshot_steps)
            step_idx = 0

            while traci.simulation.getTime() < float(self.duration_s):
                traci.simulationStep()
                step_idx += 1
                sim_t = float(traci.simulation.getTime())

                dep_ids = list(traci.simulation.getDepartedIDList())
                arr_n = int(traci.simulation.getArrivedNumber())
                tel_n = int(traci.simulation.getStartingTeleportNumber())
                total_departed += len(dep_ids)
                total_arrived += arr_n
                total_teleports += tel_n

                for vid in dep_ids:
                    vt = str(traci.vehicle.getTypeID(vid))
                    seen_vtypes[vt] = seen_vtypes.get(vt, 0) + 1
                    cat = self._category_of_vtype(vt)
                    seen_categories[cat] = seen_categories.get(cat, 0) + 1

                sig_status = self.signal_controller.step(sim_t, step_idx, traci)

                active_ids = list(traci.vehicle.getIDList())
                n_active = len(active_ids)
                max_active = max(max_active, n_active)

                edge_counts = {e: int(traci.edge.getLastStepVehicleNumber(e)) for e in INCOMING_EDGES}
                edge_halting = {e: int(traci.edge.getLastStepHaltingNumber(e)) for e in INCOMING_EDGES}
                edge_wait = {e: round(float(traci.edge.getWaitingTime(e)), 2) for e in INCOMING_EDGES}
                total_halting = sum(edge_halting.values())
                max_halting = max(max_halting, total_halting)

                step_rows.append({
                    "sim_time_s": sim_t,
                    "step_idx": step_idx,
                    "active_vehicles": n_active,
                    "departed_step": len(dep_ids),
                    "arrived_step": arr_n,
                    "cum_departed": total_departed,
                    "cum_arrived": total_arrived,
                    "N_count": edge_counts["N_in"],
                    "S_count": edge_counts["S_in"],
                    "E_count": edge_counts["E_in"],
                    "W_count": edge_counts["W_in"],
                    "N_halting": edge_halting["N_in"],
                    "S_halting": edge_halting["S_in"],
                    "E_halting": edge_halting["E_in"],
                    "W_halting": edge_halting["W_in"],
                    "total_halting": total_halting,
                    "N_wait_s": edge_wait["N_in"],
                    "S_wait_s": edge_wait["S_in"],
                    "E_wait_s": edge_wait["E_in"],
                    "W_wait_s": edge_wait["W_in"],
                    "tls_phase_idx": sig_status["phase_index"],
                    "tls_phase_name": sig_status["phase_name"],
                    "tls_ryg_state": sig_status["ryg_state"],
                    "conflict_free": sig_status["conflict_free"],
                })

                if self.cfg.gui and int(round(sim_t)) in screenshot_set:
                    tag = self.cfg.screenshot_tag or f"{self.net_cfg.network_id}_{self.sc_cfg.scenario_id}"
                    shot_path = screenshots_dir / f"{tag}_t{int(round(sim_t))}s.png"
                    traci.gui.screenshot("View #0", str(shot_path), width=1280, height=840)
                    captured_screenshots.append(str(shot_path))
                    self.logger.info("Captured SUMO-GUI screenshot: %s", shot_path)
                    time.sleep(0.5)

            remaining_active = int(traci.vehicle.getIDCount())
            pending_loaded = int(traci.simulation.getLoadedNumber())

        finally:
            if traci_started:
                try:
                    traci.close()
                except Exception as exc:
                    self.logger.warning("Exception while closing TraCI: %s", exc)

        wall_elapsed_s = round(time.perf_counter() - t_wall_start, 3)

        # Write step telemetry CSV
        if step_rows:
            with step_csv_path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=list(step_rows[0].keys()))
                writer.writeheader()
                writer.writerows(step_rows)

        # Write TLS transition CSV
        transitions = self.signal_controller.get_transition_history()
        with tls_csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["sim_time_s", "step_idx", "phase_index", "phase_name", "ryg_state", "duration_s"],
            )
            writer.writeheader()
            for tr in transitions:
                writer.writerow(asdict(tr))

        sumo_error_text = error_log_path.read_text(encoding="utf-8").strip() if error_log_path.exists() else ""

        # Aggregate tripinfo stats
        trip_stats = self._parse_tripinfo(tripinfo_path)

        run_summary = {
            "run_id": self.run_id,
            "network_id": self.net_cfg.network_id,
            "network_label": self.net_cfg.label,
            "vehicle_lanes_per_direction": self.net_cfg.vehicle_lanes_per_direction,
            "scenario_id": self.sc_cfg.scenario_id,
            "scenario_name": self.sc_cfg.display_name,
            "mode": sumo_binary,
            "seed": self.seed,
            "duration_s": self.duration_s,
            "wall_runtime_s": wall_elapsed_s,
            "vehicles_planned_in_routes": planned_route_vehicles,
            "vehicles_departed": total_departed,
            "vehicles_arrived": total_arrived,
            "vehicles_remaining_in_net": remaining_active,
            "vehicles_pending_buffer": pending_loaded,
            "total_teleports": total_teleports,
            "max_active_vehicles": max_active,
            "max_halting_vehicles": max_halting,
            "tls_transitions_count": len(transitions),
            "conflict_green_violations": getattr(self.signal_controller, "conflict_violations", 0),
            "vehicle_type_counts": seen_vtypes,
            "vehicle_category_counts": seen_categories,
            "tripinfo_summary": trip_stats,
            "sumo_errors_warnings": sumo_error_text,
            "screenshots": captured_screenshots,
            "files": {
                "step_telemetry_csv": str(step_csv_path),
                "tls_transitions_csv": str(tls_csv_path),
                "tripinfo_xml": str(tripinfo_path),
                "summary_xml": str(summary_xml_path),
                "log_file": str(self.log_file),
            },
        }
        run_summary_json_path.write_text(json.dumps(run_summary, indent=2), encoding="utf-8")

        self.logger.info(
            "Finished %s in %.2fs | departed=%d arrived=%d remaining=%d teleports=%d conflicts=%d",
            self.run_id,
            wall_elapsed_s,
            total_departed,
            total_arrived,
            remaining_active,
            total_teleports,
            run_summary["conflict_green_violations"],
        )
        return run_summary

    @staticmethod
    def _parse_tripinfo(tripinfo_path: Path) -> Dict[str, Any]:
        if not tripinfo_path.exists():
            return {}
        root = ET.parse(tripinfo_path).getroot()
        trips = root.findall("tripinfo")
        if not trips:
            return {"completed_trips": 0}
        n = len(trips)
        waits = [float(t.attrib["waitingTime"]) for t in trips]
        losses = [float(t.attrib["timeLoss"]) for t in trips]
        durs = [float(t.attrib["duration"]) for t in trips]
        return {
            "completed_trips": n,
            "mean_waiting_time_s": round(sum(waits) / n, 3),
            "mean_time_loss_s": round(sum(losses) / n, 3),
            "mean_travel_duration_s": round(sum(durs) / n, 3),
        }
