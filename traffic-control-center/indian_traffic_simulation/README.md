# Module 1: Indian Traffic Simulation Environment

**Project:** Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management  
**Module Scope:** Standalone configurable Indian urban four-way intersection simulation using Eclipse SUMO 1.27.1, Python, and TraCI. Preserves all Semester 5 backend, firmware, frontend, and experimental files untouched.

---

## Folder Structure

```text
indian_traffic_simulation/
├── configs/
│   ├── networks.json                   # Registry of four_lane and six_lane road configs
│   ├── gui_settings.xml                # Realistic SUMO-GUI vehicle/intersection viewport preset
│   ├── four_lane_*.sumocfg             # Direct SUMO/SUMO-GUI launch configs (4-lane)
│   └── six_lane_*.sumocfg              # Direct SUMO/SUMO-GUI launch configs (6-lane)
├── networks/
│   ├── four_lane/                      # 2 motorized incoming + 2 outgoing lanes/arm + sidewalks + crosswalks
│   └── six_lane/                       # 3 motorized incoming + 3 outgoing lanes/arm + sidewalks + crosswalks
├── vehicle_types/
│   ├── indian_vehicles.add.xml         # SUMO <vType> definitions for 10 Indian vehicle subtypes
│   └── vehicle_catalog.json            # Documented parameter summary & categories
├── scenarios/
│   ├── morning_peak.json               # Heavy inbound N/E rush surge + scheduled emergency runs
│   ├── normal_urban.json               # Steady off-peak mixed urban demand
│   └── evening_peak.json               # Heavy outbound S/W rush surge + scheduled emergency runs
├── routes/                             # Validated duarouter .rou.xml route files
├── scripts/
│   ├── build_networks.py               # Netconvert builder + TLS & lane validator
│   ├── scenario_loader.py              # JSON configuration loader & validator
│   ├── route_generator.py              # Seeded demand/turn/composition/emergency trip builder
│   ├── signal_controller.py            # Modular 6-phase TLS controller interface & safety verifier
│   ├── simulation_manager.py           # SUMO/TraCI runner, telemetry logger & GUI screenshot hook
│   └── run_simulation.py               # User-facing CLI entry point
├── tests/
│   └── test_module1_validation.py      # End-to-end 10-check automated validation suite
├── logs/                               # Per-run Python + TraCI execution logs
└── results/
    ├── screenshots/                    # Captured live SUMO-GUI PNG screenshots
    ├── module1_validation_results.json # Aggregated validation summary
    └── <run_id>/                       # Per-run tripinfo.xml, summary.xml, CSV telemetry & summary JSON
```

---

## Prerequisites

- **Python 3.10+** (verified with Python 3.13)
- **Eclipse SUMO 1.27.1+** with `SUMO_HOME` set and `sumo`, `sumo-gui`, `netconvert`, and `duarouter` on `PATH`
- Python packages included with SUMO (`traci`, `sumolib`)

---

## Quick Start

List available networks and scenarios:
```powershell
python "C:\Traffic Project\traffic-control-center\indian_traffic_simulation\scripts\run_simulation.py" --list
```

Run in **SUMO-GUI visualization mode**:
```powershell
# Four-lane morning peak
python "C:\Traffic Project\traffic-control-center\indian_traffic_simulation\scripts\run_simulation.py" --network four_lane --scenario morning_peak --seed 101 --gui

# Six-lane evening peak
python "C:\Traffic Project\traffic-control-center\indian_traffic_simulation\scripts\run_simulation.py" --network six_lane --scenario evening_peak --seed 101 --gui
```

Run in **headless CLI mode** (fast batch execution + logs + CSV telemetry):
```powershell
python "C:\Traffic Project\traffic-control-center\indian_traffic_simulation\scripts\run_simulation.py" --network four_lane --scenario normal_urban --seed 101 --cli
```

Override signal timings or duration via CLI without editing Python code:
```powershell
python "C:\Traffic Project\traffic-control-center\indian_traffic_simulation\scripts\run_simulation.py" --network six_lane --scenario morning_peak --seed 202 --duration 1800 --ns-green 40 --ew-green 30 --all-red 2 --cli
```

Launch directly with SUMO-GUI using pre-built `.sumocfg` files:
```powershell
sumo-gui -c "C:\Traffic Project\traffic-control-center\indian_traffic_simulation\configs\six_lane_morning_peak.sumocfg"
```

---

## Automated Validation & Rebuilding

Rebuild networks and routes from source specs:
```powershell
python "C:\Traffic Project\traffic-control-center\indian_traffic_simulation\scripts\build_networks.py"
python "C:\Traffic Project\traffic-control-center\indian_traffic_simulation\scripts\route_generator.py"
```

Run the full automated validation suite (checks all 6 network/scenario pairs + seed reproducibility):
```powershell
python "C:\Traffic Project\traffic-control-center\indian_traffic_simulation\tests\test_module1_validation.py"
```
