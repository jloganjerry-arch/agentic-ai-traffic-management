# Module 2: Traffic Data Generation & Dataset Collection

**Project:** Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management  
**Module Scope:** Automated TraCI data extraction, heterogeneous Indian vehicle classification, validation, CSV dataset storage, metadata provenance, and Pandas/Matplotlib visualization built directly on Module 1 (`indian_traffic_simulation/`). Preserves Module 1 and all Semester 5 deliverables completely untouched.

---

## Architecture & Directory Tree

```text
traffic_data_collection/
├── collectors/
│   ├── vehicle_collector.py       # Disjoint vehicle counts & 8-class Indian vehicle breakdown
│   ├── speed_collector.py         # Individual/approach/intersection mean, min, max speed (km/h)
│   ├── waiting_time_collector.py  # Current & accumulated waiting time (s) via TraCI
│   ├── queue_collector.py         # Halted count (vehicles) vs. estimated queue length (metres)
│   ├── density_collector.py       # Spatial approach density (veh/km) & per-lane density (veh/km/lane)
│   └── signal_collector.py        # Phase name, RYG state, green direction, remaining duration, transitions
├── processors/
│   ├── data_processor.py          # 1 Hz step orchestrator & canonical typed schema
│   ├── aggregation.py             # Non-double-counting approach -> intersection aggregation
│   └── data_validation.py         # Missing values, duplicates, dtypes, units & conservation checks
├── storage/
│   ├── csv_writer.py              # Per-run CSVs + combined master dataset builder + SHA-256
│   └── metadata_writer.py         # JSON metadata provenance writer
├── scripts/
│   ├── collect_traffic_data.py    # Configurable single-run CLI collector
│   ├── run_all_scenarios.py       # Runs all 6 (road x scenario) configs & builds master CSVs
│   └── generate_visualizations.py # Generates 9 high-DPI Pandas/Matplotlib figures
├── datasets/
│   ├── indian_traffic_dataset.csv               # Master approach-wise dataset
│   ├── indian_traffic_intersection_dataset.csv  # Master intersection-wide dataset
│   ├── indian_traffic_lanes_dataset.csv         # Master lane-wise dataset
│   └── runs/<simulation_id>/                    # Individual run CSVs & metadata JSONs
├── reports/
│   ├── dataset_validation_report.json
│   └── figures/                                 # 9 high-resolution PNG charts
├── logs/
├── tests/
│   └── test_module2_collection.py
├── README.md
└── MODULE2_IMPLEMENTATION_REPORT.md
```

---

## Quick Start

Collect a single scenario dataset (reusing Module 1 configurations):
```powershell
python "C:\Traffic Project\traffic-control-center\traffic_data_collection\scripts\collect_traffic_data.py" --road four_lane --scenario morning_peak --seed 42
python "C:\Traffic Project\traffic-control-center\traffic_data_collection\scripts\collect_traffic_data.py" --road six_lane --scenario normal --seed 42
```

Custom duration, sampling interval, and output folder:
```powershell
python "C:\Traffic Project\traffic-control-center\traffic_data_collection\scripts\collect_traffic_data.py" --road six_lane --scenario evening_peak --seed 101 --duration 1800 --interval 2 --output-dir "C:\Traffic Project\traffic-control-center\traffic_data_collection\datasets_custom"
```

Run all six `(four_lane, six_lane) x (morning_peak, normal_urban, evening_peak)` simulations and assemble combined master CSVs:
```powershell
python "C:\Traffic Project\traffic-control-center\traffic_data_collection\scripts\run_all_scenarios.py" --seed 42
```

Generate all 9 Pandas/Matplotlib charts from the collected datasets:
```powershell
python "C:\Traffic Project\traffic-control-center\traffic_data_collection\scripts\generate_visualizations.py"
```

Run automated tests and dataset validation checks:
```powershell
python "C:\Traffic Project\traffic-control-center\traffic_data_collection\tests\test_module2_collection.py"
```
