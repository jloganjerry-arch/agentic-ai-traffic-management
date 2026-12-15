"""Schema, unit, consistency, missing-value, and duplicate validation for Module 2 datasets."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

DATA_COLLECTION_DIR = Path(__file__).resolve().parent.parent
if str(DATA_COLLECTION_DIR) not in sys.path:
    sys.path.insert(0, str(DATA_COLLECTION_DIR))

from collectors.vehicle_collector import BUCKET_COLUMNS  # noqa: E402
from processors.aggregation import INTERSECTION_COLUMNS  # noqa: E402
from processors.data_processor import COMMON_COLUMNS  # noqa: E402


NON_NEGATIVE_NUMERIC_COLS = [
    "simulation_time_s",
    "random_seed",
    "total_vehicle_count",
    *BUCKET_COLUMNS,
    "average_speed_kmh",
    "min_speed_kmh",
    "max_speed_kmh",
    "average_waiting_time_s",
    "total_waiting_time_s",
    "total_accumulated_waiting_time_s",
    "halted_vehicle_count",
    "estimated_queue_length_m",
    "traffic_density_veh_per_km",
    "lane_density_veh_per_km_per_lane",
    "remaining_phase_duration_s",
]


def validate_dataset_df(
    approach_df: pd.DataFrame,
    intersection_df: Optional[pd.DataFrame] = None,
) -> Dict[str, Any]:
    """Validate schema, types, units, missing values, duplicates, and cross-table vehicle conservation."""
    missing_cols = [c for c in COMMON_COLUMNS if c not in approach_df.columns]
    if missing_cols:
        raise AssertionError(f"Approach dataset missing required columns: {missing_cols}")

    missing_values_count = int(approach_df[COMMON_COLUMNS].isna().sum().sum())
    if missing_values_count != 0:
        raise AssertionError(f"Approach dataset contains {missing_values_count} missing values")

    dup_count = int(
        approach_df.duplicated(subset=["simulation_id", "simulation_time_s", "approach", "lane_id"]).sum()
    )
    if dup_count != 0:
        raise AssertionError(f"Approach dataset contains {dup_count} duplicate records")

    # Numeric bounds and unit sanity checks
    for col in NON_NEGATIVE_NUMERIC_COLS:
        if not pd.api.types.is_numeric_dtype(approach_df[col]):
            raise AssertionError(f"Column {col} is not numeric dtype: {approach_df[col].dtype}")
        if (approach_df[col] < 0).any():
            raise AssertionError(f"Negative values detected in {col}")

    # Vehicle classification identity: sum of 8 classes == total_vehicle_count
    class_sum = approach_df[list(BUCKET_COLUMNS)].sum(axis=1)
    class_mismatch = int((class_sum != approach_df["total_vehicle_count"]).sum())
    if class_mismatch != 0:
        raise AssertionError(f"{class_mismatch} rows fail classification sum == total_vehicle_count")

    # Speed sanity: min <= avg <= max and max <= 120 km/h (max ambulance 75 km/h * 1.35 ~ 101 km/h)
    spd_bad = int(
        (
            (approach_df["min_speed_kmh"] > approach_df["average_speed_kmh"] + 1e-3)
            | (approach_df["average_speed_kmh"] > approach_df["max_speed_kmh"] + 1e-3)
            | (approach_df["max_speed_kmh"] > 125.0)
        ).sum()
    )
    if spd_bad != 0:
        raise AssertionError(f"{spd_bad} rows violate speed bounds/ordering")

    # Halted count <= total vehicle count on every row
    q_bad = int((approach_df["halted_vehicle_count"] > approach_df["total_vehicle_count"]).sum())
    if q_bad != 0:
        raise AssertionError(f"{q_bad} rows have halted_vehicle_count > total_vehicle_count")

    # Cross-check approach-wise aggregation against intersection-wide dataset (zero double-counting)
    inter_missing = 0
    inter_dup = 0
    if intersection_df is not None:
        missing_icols = [c for c in INTERSECTION_COLUMNS if c not in intersection_df.columns]
        if missing_icols:
            raise AssertionError(f"Intersection dataset missing columns: {missing_icols}")

        inter_missing = int(intersection_df[INTERSECTION_COLUMNS].isna().sum().sum())
        if inter_missing != 0:
            raise AssertionError(f"Intersection dataset has {inter_missing} missing values")

        inter_dup = int(
            intersection_df.duplicated(subset=["simulation_id", "simulation_time_s"]).sum()
        )
        if inter_dup != 0:
            raise AssertionError(f"Intersection dataset has {inter_dup} duplicate rows")

        grouped = (
            approach_df.groupby(["simulation_id", "simulation_time_s"], as_index=False)[
                ["total_vehicle_count", "halted_vehicle_count", *BUCKET_COLUMNS]
            ]
            .sum()
            .sort_values(["simulation_id", "simulation_time_s"])
            .reset_index(drop=True)
        )
        inter_sorted = (
            intersection_df.sort_values(["simulation_id", "simulation_time_s"])
            .reset_index(drop=True)
        )
        if len(grouped) != len(inter_sorted):
            raise AssertionError("Row count mismatch between grouped approach data and intersection table")

        for col in ("total_vehicle_count", "halted_vehicle_count", *BUCKET_COLUMNS):
            diff = int((grouped[col] != inter_sorted[col]).sum())
            if diff != 0:
                raise AssertionError(f"Aggregation mismatch on {col}: {diff} rows differ")

        part_sum = (
            inter_sorted["total_vehicle_count"]
            + inter_sorted["in_junction_vehicle_count"]
            + inter_sorted["outgoing_vehicle_count"]
        )
        part_mismatch = int((part_sum != inter_sorted["total_network_active_vehicles"]).sum())
        if part_mismatch != 0:
            raise AssertionError(f"{part_mismatch} rows fail active vehicle partition conservation")

    return {
        "valid": True,
        "approach_records": int(len(approach_df)),
        "intersection_records": int(len(intersection_df)) if intersection_df is not None else 0,
        "missing_values_count": missing_values_count + inter_missing,
        "duplicate_records_count": dup_count + inter_dup,
        "classification_mismatches": 0,
        "aggregation_mismatches": 0,
    }
