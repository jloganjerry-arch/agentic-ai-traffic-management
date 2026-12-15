"""Automated unit and live-SUMO integration tests for Module 2 traffic data collection."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

TESTS_DIR = Path(__file__).resolve().parent
DATA_COLLECTION_DIR = TESTS_DIR.parent
SCRIPTS_DIR = DATA_COLLECTION_DIR / "scripts"
for p in (str(DATA_COLLECTION_DIR), str(SCRIPTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from collect_traffic_data import collect_simulation_data, normalize_scenario_name  # noqa: E402
from collectors.density_collector import DensityCollector  # noqa: E402
from collectors.queue_collector import QueueCollector  # noqa: E402
from collectors.signal_collector import resolve_active_green_direction  # noqa: E402
from collectors.speed_collector import compute_speed_stats  # noqa: E402
from collectors.vehicle_collector import BUCKET_COLUMNS, classify_vehicles  # noqa: E402
from collectors.waiting_time_collector import _summarize_waits  # noqa: E402
from processors.aggregation import aggregate_intersection_step  # noqa: E402
from processors.data_validation import validate_dataset_df  # noqa: E402
from storage.csv_writer import compute_sha256  # noqa: E402


class TestModule2CollectorsAndValidation(unittest.TestCase):
    def test_vehicle_classification_all_10_subtypes(self) -> None:
        vids = [f"v{i}" for i in range(10)]
        vtypes = {
            "v0": "motorcycle",
            "v1": "scooter",
            "v2": "auto_rickshaw",
            "v3": "hatchback",
            "v4": "sedan",
            "v5": "suv",
            "v6": "bus",
            "v7": "truck",
            "v8": "ambulance",
            "v9": "fire_engine",
        }
        counts = classify_vehicles(vids, vtypes)
        self.assertEqual(counts["total_vehicle_count"], 10)
        self.assertEqual(counts["car_count"], 2)  # hatchback + sedan
        self.assertEqual(counts["emergency_vehicle_count"], 2)  # ambulance + fire_engine
        self.assertEqual(sum(counts[c] for c in BUCKET_COLUMNS), 10)

    def test_speed_collector_math_and_empty(self) -> None:
        stats = compute_speed_stats(["a", "b"], {"a": 10.0, "b": 5.0})
        self.assertAlmostEqual(stats["average_speed_kmh"], 27.0)
        self.assertAlmostEqual(stats["min_speed_kmh"], 18.0)
        self.assertAlmostEqual(stats["max_speed_kmh"], 36.0)
        empty = compute_speed_stats([], {})
        self.assertEqual(empty["average_speed_kmh"], 0.0)

    def test_waiting_time_collector_math(self) -> None:
        waits = _summarize_waits(["a", "b"], {"a": 4.0, "b": 6.0}, {"a": 10.0, "b": 15.0})
        self.assertEqual(waits["average_waiting_time_s"], 5.0)
        self.assertEqual(waits["total_waiting_time_s"], 10.0)
        self.assertEqual(waits["total_accumulated_waiting_time_s"], 25.0)

    def test_queue_collector_separates_count_and_metres(self) -> None:
        class FakeTraCI:
            class vehicle:
                @staticmethod
                def getLength(vid):
                    return {"b": 10.8, "m": 2.0}[vid[0]]

                @staticmethod
                def getMinGap(vid):
                    return {"b": 2.8, "m": 0.9}[vid[0]]

        qc = QueueCollector({"North": ["N_in_1"]})
        res = qc.collect(
            FakeTraCI,
            approach_vehicles={"North": ["b1", "m1", "c1"]},
            lane_vehicles={"N_in_1": ["b1", "m1", "c1"]},
            veh_speeds_ms={"b1": 0.0, "m1": 0.05, "c1": 8.0},
            veh_types={"b1": "bus", "m1": "motorcycle", "c1": "sedan"},
        )
        # b1 + m1 halted (count = 2), lengths (10.8+2.8) + (2.0+0.9) = 16.5 m
        self.assertEqual(res["approaches"]["North"]["halted_vehicle_count"], 2)
        self.assertAlmostEqual(res["approaches"]["North"]["estimated_queue_length_m"], 16.5)

    def test_density_collector_units(self) -> None:
        dc = DensityCollector({"North": ["N_in_1", "N_in_2"]}, {"N_in_1": 250.0, "N_in_2": 250.0})
        res = dc.collect(
            approach_counts={"North": {"total_vehicle_count": 10}},
            lane_counts={"N_in_1": {"total_vehicle_count": 6}, "N_in_2": {"total_vehicle_count": 4}},
        )
        # 10 veh on 0.25 km corridor = 40.0 veh/km; across 2 lanes = 20.0 veh/km/lane
        self.assertAlmostEqual(res["approaches"]["North"]["traffic_density_veh_per_km"], 40.0)
        self.assertAlmostEqual(res["approaches"]["North"]["lane_density_veh_per_km_per_lane"], 20.0)

    def test_signal_direction_mapping_and_aliases(self) -> None:
        self.assertEqual(resolve_active_green_direction("NS_GREEN"), "NS")
        self.assertEqual(resolve_active_green_direction("EW_GREEN"), "EW")
        self.assertEqual(resolve_active_green_direction("ALL_RED_NS_TO_EW"), "ALL_RED")
        self.assertEqual(normalize_scenario_name("normal"), "normal_urban")

    def test_validator_catches_bad_rows(self) -> None:
        good_row = {
            "simulation_id": "test_sim",
            "timestamp": "2026-01-01T00:00:01Z",
            "simulation_time_s": 1.0,
            "random_seed": 42,
            "road_configuration": "four_lane",
            "traffic_scenario": "normal_urban",
            "approach": "North",
            "lane_id": "N_in[1..2]",
            "total_vehicle_count": 2,
            "motorcycle_count": 1,
            "scooter_count": 0,
            "auto_count": 1,
            "car_count": 0,
            "suv_count": 0,
            "bus_count": 0,
            "truck_count": 0,
            "emergency_vehicle_count": 0,
            "average_speed_kmh": 20.0,
            "min_speed_kmh": 0.0,
            "max_speed_kmh": 40.0,
            "average_waiting_time_s": 2.0,
            "total_waiting_time_s": 4.0,
            "total_accumulated_waiting_time_s": 4.0,
            "halted_vehicle_count": 1,
            "estimated_queue_length_m": 2.9,
            "traffic_density_veh_per_km": 8.0,
            "lane_density_veh_per_km_per_lane": 4.0,
            "traffic_signal_phase": "NS_GREEN",
            "traffic_signal_state": "gGGgrrrr",
            "active_green_direction": "NS",
            "remaining_phase_duration_s": 29.0,
        }
        df = pd.DataFrame([good_row])
        self.assertTrue(validate_dataset_df(df)["valid"])

        # Negative test: class sum mismatch
        bad_df = df.copy()
        bad_df.loc[0, "motorcycle_count"] = 0
        with self.assertRaises(AssertionError):
            validate_dataset_df(bad_df)

        # Negative test: duplicate record
        dup_df = pd.concat([df, df], ignore_index=True)
        with self.assertRaises(AssertionError):
            validate_dataset_df(dup_df)

    def test_live_sumo_collection_six_lane_normal_alias_and_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            meta = collect_simulation_data(
                road="six_lane",
                scenario="normal",
                seed=42,
                duration_s=120,
                sampling_interval_s=1,
                output_dir=Path(td),
                simulation_id="test_six_lane_normal_s42",
            )
            self.assertEqual(meta["traffic_scenario"], "normal_urban")
            self.assertEqual(meta["records_generated"]["approach_records"], 480)
            self.assertEqual(meta["records_generated"]["intersection_records"], 120)
            self.assertEqual(meta["records_generated"]["lane_records"], 1440)
            self.assertEqual(meta["total_teleports"], 0)
            self.assertTrue(meta["validation"]["valid"])

            app_csv = Path(meta["datasets"]["approach_csv"])
            inter_csv = Path(meta["datasets"]["intersection_csv"])
            self.assertEqual(compute_sha256(app_csv), meta["datasets"]["approach_sha256"])
            self.assertEqual(compute_sha256(inter_csv), meta["datasets"]["intersection_sha256"])

            app_df = pd.read_csv(app_csv)
            inter_df = pd.read_csv(inter_csv)
            self.assertTrue(validate_dataset_df(app_df, inter_df)["valid"])

    def test_master_datasets_present_and_valid(self) -> None:
        app_master = DATA_COLLECTION_DIR / "datasets" / "indian_traffic_dataset.csv"
        inter_master = DATA_COLLECTION_DIR / "datasets" / "indian_traffic_intersection_dataset.csv"
        if app_master.exists() and inter_master.exists():
            app_df = pd.read_csv(app_master)
            inter_df = pd.read_csv(inter_master)
            res = validate_dataset_df(app_df, inter_df)
            self.assertTrue(res["valid"])
            self.assertEqual(res["missing_values_count"], 0)
            self.assertEqual(res["duplicate_records_count"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
