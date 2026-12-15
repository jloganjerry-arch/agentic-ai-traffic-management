# Module 2: Traffic Data Generation & Dataset Collection — Implementation Report

**Project:** Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management  
**Module Location:** `C:\Traffic Project\traffic-control-center\traffic_data_collection\`  
**Integration Dependency:** Module 1 (`C:\Traffic Project\traffic-control-center\indian_traffic_simulation\`) — imported read-only; zero Module 1 or Semester 5 files modified  
**Simulation Engine Verified:** `SUMO 1.27.1 (TraCI API 22)`  

---

## 1. Executive Summary

Module 2 implements a modular, non-destructive TraCI data collection, processing, validation, serialization, and visualization pipeline on top of Module 1's four-way Indian urban traffic intersections (`four_lane` 2+2 motorized lanes and `six_lane` 3+3 motorized lanes across `morning_peak`, `normal_urban`, and `evening_peak`).

Executing the full six-scenario batch (`seed=42`, `3,600 s` per simulation, `1 s` sampling interval) produced **86,400 validated approach-level records**, **21,600 validated intersection-level records**, lane-level records, signal transition logs, run metadata manifests with SHA-256 checksums, and **9 analytical charts** under `reports/figures/`. All automated unit and live SUMO integration tests (`9/9`) and master dataset consistency checks passed with zero missing values, zero duplicate keys, zero classification mismatches, zero aggregation mismatches, and zero SUMO teleports across all six runs.

---

## 2. Architecture & Module Structure

```
traffic_data_collection/
├── collectors/
│   ├── __init__.py
│   ├── vehicle_collector.py        # Disjoint incoming/junction/outgoing counts & 8-bucket Indian vehicle classification
│   ├── speed_collector.py          # Approach, lane, and intersection mean/min/max speeds (km/h)
│   ├── waiting_time_collector.py   # Step waiting time (s) and accumulated waiting time (s)
│   ├── queue_collector.py          # Separated halted_vehicle_count (veh) vs estimated_queue_length_m (m)
│   ├── density_collector.py        # Approach veh/km and lane-normalized veh/km/lane
│   └── signal_collector.py         # Active 6-phase TLS state, active green direction, remaining duration, transitions
├── processors/
│   ├── __init__.py
│   ├── data_processor.py           # Canonical 31-column approach and lane row builders
│   ├── aggregation.py              # Weighted speed/wait and additive count/queue intersection aggregator (38 columns)
│   └── data_validation.py          # Schema, bounds, NaN, duplicate, classification sum, & intersection consistency checks
├── storage/
│   ├── __init__.py
│   ├── csv_writer.py               # CSV serialization, SHA-256 calculation, and combined master dataset builder
│   └── metadata_writer.py          # Run manifest & provenance JSON writer
├── scripts/
│   ├── collect_traffic_data.py     # Single-run CLI & collect_simulation_data() orchestrator
│   ├── run_all_scenarios.py        # Batch runner for all 6 (road x scenario) configs + validation report
│   └── generate_visualizations.py  # 9-figure 300 DPI Matplotlib/Pandas analytical visualization generator
├── datasets/
│   ├── indian_traffic_dataset.csv              # 86,400 approach-level rows (31 columns)
│   ├── indian_traffic_intersection_dataset.csv # 21,600 intersection-level rows (38 columns)
│   ├── indian_traffic_lanes_dataset.csv        # Combined motorized incoming lane-level dataset
│   └── runs/<simulation_id>/                   # Individual approach, intersection, lane, transitions CSVs + metadata JSON
├── reports/
│   ├── dataset_validation_report.json          # Master verification summary & file SHA-256 digests
│   └── figures/                                # 01_... through 09_... 300 DPI PNG visualizations
├── tests/
│   └── test_module2_collection.py              # 9 unit, validator negative, live SUMO, and master dataset tests
├── README.md
└── MODULE2_IMPLEMENTATION_REPORT.md
```

---

## 3. Measurement Methodology & Metric Definitions

### 3.1 Spatial Scope & Non-Double-Counting
- **Motorized Incoming Lanes Only:** Measurements focus exclusively on motorized approach edges (`N_in_1..N`, `S_in_1..N`, `E_in_1..N`, `W_in_1..N`), excluding pedestrian sidewalk lanes (`*_0`).
- **Disjoint Active Network Partition:** Every vehicle returned by `traci.vehicle.getIDList()` is partitioned strictly into three mutually exclusive zones so intersection-level telemetry never double-counts vehicles traversing approaches, internal junction links (`:J_CENTER_*`), or exit edges (`*_out`):
  $$\text{incoming\_vehicle\_count} + \text{in\_junction\_vehicle\_count} + \text{outgoing\_vehicle\_count} = \text{total\_network\_active\_vehicles}$$

### 3.2 Vehicle Classification Mapping
All 10 Module 1 `vType` definitions map cleanly onto the 8 output columns, preserving exact equality $\sum \text{class\_count} = \text{total\_vehicle\_count}$:

| Output Column | Module 1 SUMO `vType` IDs | Observed Master Occupancy Share |
| :--- | :--- | ---: |
| `motorcycle_count` | `motorcycle` | 26.75% |
| `scooter_count` | `scooter` | 17.13% |
| `auto_count` | `auto_rickshaw` | 15.34% |
| `car_count` | `hatchback`, `sedan` | 24.54% |
| `suv_count` | `suv` | 7.06% |
| `bus_count` | `bus` | 5.09% |
| `truck_count` | `truck` | 3.88% |
| `emergency_vehicle_count` | `ambulance`, `fire_engine` | 0.22% |

### 3.3 Separated Queue, Speed, Waiting Time & Density Definitions
- **Speed (`km/h`):** Converted from TraCI `m/s` ($\times 3.6$); `average_speed_kmh`, `min_speed_kmh`, `max_speed_kmh` default to `0.0` when `total_vehicle_count == 0`. Intersection-level `average_speed_kmh` is vehicle-weighted across all four approaches.
- **Waiting Time (`s`):** Captures both instantaneous step wait (`traci.vehicle.getWaitingTime`) and trip-accumulated wait (`traci.vehicle.getAccumulatedWaitingTime`), reported as `average_waiting_time_s`, `total_waiting_time_s`, and `total_accumulated_waiting_time_s`.
- **Queue Separation:**
  - `halted_vehicle_count` (integer, vehicles): Vehicles on incoming lanes with speed $< 0.1\text{ m/s}$.
  - `estimated_queue_length_m` (float, metres): $\sum_{v \in \text{halted}} (\text{length}_v + \text{minGap}_v)$ using SUMO `vType` geometry rather than raw halting count.
- **Density:** Approach length $L$ is resolved dynamically via `traci.lane.getLength(...)`:
  - `traffic_density_veh_per_km` = $\frac{N}{L / 1000}$
  - `lane_density_veh_per_km_per_lane` = $\frac{\text{traffic\_density\_veh\_per\_km}}{k_{\text{lanes}}}$ ($k_{\text{lanes}} = 2$ for `four_lane`, $3$ for `six_lane`).
- **Signal Telemetry:** Reads live phase index/name (`NS_GREEN`, `NS_YELLOW`, `NS_ALL_RED`, `EW_GREEN`, `EW_YELLOW`, `EW_ALL_RED`), full TraCI RYG string (`traffic_signal_state`), normalized direction (`NS`, `EW`, `YELLOW_CLEARANCE`, `ALL_RED`), `remaining_phase_duration_s`, and logs phase transitions (`signal_transitions.csv`).

---

## 4. Dataset Schemas

1. **Approach Dataset (`indian_traffic_dataset.csv`, 31 columns, 86,400 rows):**
   `simulation_id`, `timestamp`, `simulation_time_s`, `random_seed`, `road_configuration`, `traffic_scenario`, `approach`, `lane_id`, `total_vehicle_count`, `motorcycle_count`, `scooter_count`, `auto_count`, `car_count`, `suv_count`, `bus_count`, `truck_count`, `emergency_vehicle_count`, `average_speed_kmh`, `min_speed_kmh`, `max_speed_kmh`, `average_waiting_time_s`, `total_waiting_time_s`, `total_accumulated_waiting_time_s`, `halted_vehicle_count`, `estimated_queue_length_m`, `traffic_density_veh_per_km`, `lane_density_veh_per_km_per_lane`, `traffic_signal_phase`, `traffic_signal_state`, `active_green_direction`, `remaining_phase_duration_s`.

2. **Intersection Dataset (`indian_traffic_intersection_dataset.csv`, 38 columns, 21,600 rows):**
   Adds intersection diagnostics (`north_vehicle_count`, `south_vehicle_count`, `east_vehicle_count`, `west_vehicle_count`, `total_network_active_vehicles`, `in_junction_vehicle_count`, `outgoing_vehicle_count`) to the canonical 31-column structure (`approach="INTERSECTION"`, `lane_id="N_S_E_W_INCOMING"`).

---

## 5. Experimental Simulation & Validation Results (`seed=42`, `3,600 s`)

### 5.1 Scenario Throughput & Integrity (`reports/dataset_validation_report.json`)

| Simulation ID | Inserted | Departed | Arrived | Remaining | Teleports | Approach Rows | Inter Rows | Errors/Warnings |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `four_lane__morning_peak__seed42` | 2,075 | 2,075 | 2,054 | 21 | 0 | 14,400 | 3,600 | None |
| `four_lane__normal_urban__seed42` | 1,591 | 1,591 | 1,563 | 28 | 0 | 14,400 | 3,600 | None |
| `four_lane__evening_peak__seed42` | 2,132 | 2,132 | 2,105 | 27 | 0 | 14,400 | 3,600 | None |
| `six_lane__morning_peak__seed42` | 2,902 | 2,902 | 2,870 | 32 | 0 | 14,400 | 3,600 | None |
| `six_lane__normal_urban__seed42` | 2,212 | 2,212 | 2,173 | 39 | 0 | 14,400 | 3,600 | None |
| `six_lane__evening_peak__seed42` | 2,983 | 2,983 | 2,946 | 37 | 0 | 14,400 | 3,600 | None |

### 5.2 Intersection Performance Summary Across All 3,600 Seconds

| Road Config | Scenario | Mean Active Veh | Max Active Veh | Mean Speed (km/h) | Mean Wait (s) | Mean Halted (veh) | Mean Queue (m) | Mean Density (veh/km) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `four_lane` | `normal_urban` | 15.55 | 23 | 25.69 | 4.57 | 5.43 | 26.96 | 16.26 |
| `four_lane` | `morning_peak` | 24.33 | 46 | 22.31 | 5.94 | 9.60 | 45.11 | 25.45 |
| `four_lane` | `evening_peak` | 26.57 | 53 | 21.27 | 6.35 | 10.97 | 53.14 | 27.79 |
| `six_lane` | `normal_urban` | 22.80 | 37 | 23.96 | 5.88 | 8.77 | 42.62 | 24.21 |
| `six_lane` | `morning_peak` | 55.75 | 125 | 15.88 | 10.77 | 31.01 | 145.47 | 59.19 |
| `six_lane` | `evening_peak` | 73.54 | 148 | 13.02 | 12.44 | 43.04 | 219.79 | 78.06 |

### 5.3 Master Validation & SHA-256 Digests
- `master_validation.valid`: `True`
- `missing_values_count`: `0`
- `duplicate_records_count`: `0`
- `classification_mismatches`: `0`
- `aggregation_mismatches`: `0`
- `indian_traffic_dataset.csv`: SHA-256 `fc9ddef3e8c13f1da64c6618c05ac694eb7478094986c68911318a64211ae1b5`
- `indian_traffic_intersection_dataset.csv`: SHA-256 `39ed8d1a9d18b55ce5103d0d38c7dea3a9e11f5dca8802199eb48ad4fb5410b8`
- `indian_traffic_lanes_dataset.csv`: SHA-256 `8fd1e5c137a4ae61273703813c3b10745ff593ac9bf88db4892b5764f7230c5b`

---

## 6. Visualizations (`reports/figures/`)

All nine plots were rendered cleanly from the master CSVs at 300 DPI:
1. `01_vehicle_count_vs_time.png` — Incoming vehicle count (30 s rolling mean) across all 6 runs.
2. `02_avg_speed_vs_time.png` — Intersection weighted speed degradation during morning and evening peak congestion.
3. `03_waiting_time_vs_time.png` — Average waiting time trajectories by road layout and scenario.
4. `04_queue_length_vs_time.png` — Estimated physical queue length (m) evolution across peak vs. normal demand.
5. `05_traffic_density_vs_time.png` — Intersection density (veh/km) time series.
6. `06_vehicle_composition_distribution.png` — Heterogeneous Indian vehicle composition share across scenarios.
7. `07_approach_vehicle_count_comparison.png` — Approach-wise (North, South, East, West) mean load comparison.
8. `08_approach_avg_waiting_time.png` — Approach-wise average waiting time distribution across configurations.
9. `09_signal_phase_timeline.png` — 6-phase TLS phase transitions and remaining duration sawtooth curves (`0–240 s`).

---

## 7. Automated Test Verification

Executed `tests/test_module2_collection.py` (`unittest`):
- `test_density_collector_units` — **ok**
- `test_live_sumo_collection_six_lane_normal_alias_and_metadata` (`120 s` live TraCI run) — **ok** (`valid=True`, `480` approach rows, `120` intersection rows)
- `test_master_datasets_present_and_valid` — **ok** (`86,400` approach rows, `21,600` intersection rows)
- `test_queue_collector_separates_count_and_metres` — **ok**
- `test_signal_direction_mapping_and_aliases` — **ok**
- `test_speed_collector_math_and_empty` — **ok**
- `test_validator_catches_bad_rows` — **ok**
- `test_vehicle_classification_all_10_subtypes` — **ok**
- `test_waiting_time_collector_math` — **ok**

**Result:** `Ran 9 tests in 5.512s — OK`
