"""Generate all 9 required Pandas/Matplotlib visualizations strictly from collected Module 2 CSVs."""

from __future__ import annotations

from pathlib import Path
from typing import List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


DATA_COLLECTION_DIR = Path(__file__).resolve().parent.parent
DATASETS_DIR = DATA_COLLECTION_DIR / "datasets"
FIGURES_DIR = DATA_COLLECTION_DIR / "reports" / "figures"

SCENARIO_COLORS = {
    "morning_peak": "#d95f02",
    "normal_urban": "#1b9e77",
    "evening_peak": "#7570b3",
}
SCENARIO_LABELS = {
    "morning_peak": "Morning Peak",
    "normal_urban": "Normal Urban",
    "evening_peak": "Evening Peak",
}
APPROACH_COLORS = {
    "North": "#1f77b4",
    "South": "#ff7f0e",
    "East": "#2ca02c",
    "West": "#d62728",
}


def _rolling(series: pd.Series, window: int = 30) -> pd.Series:
    return series.rolling(window=window, min_periods=1).mean()


def generate_all_charts(
    approach_csv: Path | None = None,
    intersection_csv: Path | None = None,
    out_dir: Path | None = None,
) -> List[Path]:
    app_path = approach_csv or (DATASETS_DIR / "indian_traffic_dataset.csv")
    inter_path = intersection_csv or (DATASETS_DIR / "indian_traffic_intersection_dataset.csv")
    fig_dir = out_dir or FIGURES_DIR
    fig_dir.mkdir(parents=True, exist_ok=True)

    app_df = pd.read_csv(app_path)
    inter_df = pd.read_csv(inter_path)

    plt.rcParams.update({
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.labelsize": 10,
        "legend.fontsize": 9,
        "figure.dpi": 150,
    })

    saved: List[Path] = []

    # 1..5: Time-series comparisons (2 panels: Four-Lane vs Six-Lane, 30s rolling mean)
    ts_specs = [
        ("01_vehicle_count_vs_time.png", "total_vehicle_count", "Active Incoming Vehicle Count (veh)", "1. Incoming Vehicle Count vs. Simulation Time (30 s Rolling Mean)"),
        ("02_avg_speed_vs_time.png", "average_speed_kmh", "Average Approach Speed (km/h)", "2. Average Vehicle Speed vs. Simulation Time (30 s Rolling Mean)"),
        ("03_waiting_time_vs_time.png", "average_waiting_time_s", "Average Waiting Time (s)", "3. Average Waiting Time vs. Simulation Time (30 s Rolling Mean)"),
        ("04_queue_length_vs_time.png", "estimated_queue_length_m", "Estimated Physical Queue Length (m)", "4. Estimated Queue Length (m) vs. Simulation Time (30 s Rolling Mean)"),
        ("05_traffic_density_vs_time.png", "traffic_density_veh_per_km", "Corridor Traffic Density (veh/km)", "5. Traffic Density vs. Simulation Time (30 s Rolling Mean)"),
    ]

    for fname, col, ylabel, suptitle in ts_specs:
        fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6), sharey=True)
        for ax, road in zip(axes, ["four_lane", "six_lane"]):
            sub_road = inter_df[inter_df["road_configuration"] == road]
            for sc in ["morning_peak", "normal_urban", "evening_peak"]:
                s = sub_road[sub_road["traffic_scenario"] == sc].sort_values("simulation_time_s")
                if not s.empty:
                    ax.plot(
                        s["simulation_time_s"],
                        _rolling(s[col], 30),
                        label=SCENARIO_LABELS[sc],
                        color=SCENARIO_COLORS[sc],
                        linewidth=1.7,
                    )
            ax.set_title("Four-Lane (2+2)" if road == "four_lane" else "Six-Lane (3+3)")
            ax.set_xlabel("Simulation Time (s)")
            ax.set_ylabel(ylabel)
            ax.grid(True, alpha=0.3)
            ax.legend(frameon=True)
        fig.suptitle(suptitle, fontweight="bold")
        fig.tight_layout()
        out_p = fig_dir / fname
        fig.savefig(out_p, dpi=300)
        plt.close(fig)
        saved.append(out_p)

    # 6. Vehicle Composition Distribution (by scenario, averaged from collected records)
    comp_cols = [
        ("motorcycle_count", "Motorcycle"),
        ("scooter_count", "Scooter"),
        ("auto_count", "Auto-Rickshaw"),
        ("car_count", "Car (Hatch/Sedan)"),
        ("suv_count", "SUV"),
        ("bus_count", "Bus"),
        ("truck_count", "Truck"),
        ("emergency_vehicle_count", "Emergency"),
    ]
    comp_summary = inter_df.groupby("traffic_scenario")[[c for c, _ in comp_cols] + ["total_vehicle_count"]].sum()
    pct_df = pd.DataFrame(index=comp_summary.index)
    for col, lbl in comp_cols:
        pct_df[lbl] = (comp_summary[col] / comp_summary["total_vehicle_count"]) * 100.0
    pct_df = pct_df.loc[["morning_peak", "normal_urban", "evening_peak"]]

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    pct_df.T.plot(
        kind="bar",
        ax=ax,
        color=[SCENARIO_COLORS[k] for k in pct_df.index],
        width=0.76,
    )
    ax.set_title("6. Heterogeneous Indian Vehicle Composition Across Scenarios (Real TraCI Occupancy Share)", fontweight="bold")
    ax.set_ylabel("Observed Vehicle-Time Share (%)")
    ax.set_xlabel("Vehicle Class")
    ax.legend([SCENARIO_LABELS[k] for k in pct_df.index], title="Scenario")
    ax.grid(True, axis="y", alpha=0.3)
    plt.xticks(rotation=22, ha="right")
    fig.tight_layout()
    p6 = fig_dir / "06_vehicle_composition_distribution.png"
    fig.savefig(p6, dpi=300)
    plt.close(fig)
    saved.append(p6)

    # 7. Approach-Wise Vehicle Count Comparison
    app_means = (
        app_df.groupby(["road_configuration", "traffic_scenario", "approach"])["total_vehicle_count"]
        .mean()
        .reset_index()
    )
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8), sharey=True)
    for ax, road in zip(axes, ["four_lane", "six_lane"]):
        sub = app_means[app_means["road_configuration"] == road]
        piv = sub.pivot(index="traffic_scenario", columns="approach", values="total_vehicle_count").loc[
            ["morning_peak", "normal_urban", "evening_peak"], ["North", "South", "East", "West"]
        ]
        piv.index = [SCENARIO_LABELS[k] for k in piv.index]
        piv.plot(kind="bar", ax=ax, color=[APPROACH_COLORS[a] for a in ["North", "South", "East", "West"]])
        ax.set_title("Four-Lane Intersection" if road == "four_lane" else "Six-Lane Intersection")
        ax.set_ylabel("Mean Active Approach Vehicles")
        ax.set_xlabel("Traffic Scenario")
        ax.grid(True, axis="y", alpha=0.3)
        ax.tick_params(axis="x", rotation=10)
    fig.suptitle("7. Approach-Wise Mean Vehicle Count Comparison", fontweight="bold")
    fig.tight_layout()
    p7 = fig_dir / "07_approach_vehicle_count_comparison.png"
    fig.savefig(p7, dpi=300)
    plt.close(fig)
    saved.append(p7)

    # 8. Approach-Wise Average Waiting Time
    wait_means = (
        app_df.groupby(["road_configuration", "traffic_scenario", "approach"])["average_waiting_time_s"]
        .mean()
        .reset_index()
    )
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8), sharey=True)
    for ax, road in zip(axes, ["four_lane", "six_lane"]):
        sub = wait_means[wait_means["road_configuration"] == road]
        piv = sub.pivot(index="traffic_scenario", columns="approach", values="average_waiting_time_s").loc[
            ["morning_peak", "normal_urban", "evening_peak"], ["North", "South", "East", "West"]
        ]
        piv.index = [SCENARIO_LABELS[k] for k in piv.index]
        piv.plot(kind="bar", ax=ax, color=[APPROACH_COLORS[a] for a in ["North", "South", "East", "West"]])
        ax.set_title("Four-Lane Intersection" if road == "four_lane" else "Six-Lane Intersection")
        ax.set_ylabel("Mean Vehicle Waiting Time (s)")
        ax.set_xlabel("Traffic Scenario")
        ax.grid(True, axis="y", alpha=0.3)
        ax.tick_params(axis="x", rotation=10)
    fig.suptitle("8. Approach-Wise Average Waiting Time Comparison", fontweight="bold")
    fig.tight_layout()
    p8 = fig_dir / "08_approach_avg_waiting_time.png"
    fig.savefig(p8, dpi=300)
    plt.close(fig)
    saved.append(p8)

    # 9. Traffic Signal Phase Timeline (zoomed 0..240 s window on four_lane morning_peak & normal_urban)
    phase_map = {
        "NS_GREEN": 3,
        "NS_YELLOW": 2,
        "ALL_RED_NS_TO_EW": 0,
        "EW_GREEN": 1,
        "EW_YELLOW": 2,
        "ALL_RED_EW_TO_NS": 0,
    }
    fig, axes = plt.subplots(2, 1, figsize=(12.0, 5.4), sharex=True)
    for ax, sc in zip(axes, ["morning_peak", "normal_urban"]):
        sub = inter_df[
            (inter_df["road_configuration"] == "four_lane")
            & (inter_df["traffic_scenario"] == sc)
            & (inter_df["simulation_time_s"] <= 240)
        ].sort_values("simulation_time_s")
        vals = sub["traffic_signal_phase"].map(lambda x: phase_map.get(x, 0))
        ax.step(sub["simulation_time_s"], vals, where="post", color=SCENARIO_COLORS[sc], linewidth=1.8, label="Signal Phase State")
        ax2 = ax.twinx()
        ax2.plot(sub["simulation_time_s"], sub["remaining_phase_duration_s"], color="#555555", alpha=0.55, linestyle="--", linewidth=1.1, label="Remaining (s)")
        ax.set_yticks([0, 1, 2, 3])
        ax.set_yticklabels(["ALL_RED", "EW_GREEN", "YELLOW", "NS_GREEN"])
        ax.set_title(f"Four-Lane {SCENARIO_LABELS[sc]} — 6-Phase Signal Timeline (0–240 s)")
        ax.grid(True, alpha=0.3)
        ax2.set_ylabel("Remaining Phase (s)", color="#555555")
    axes[-1].set_xlabel("Simulation Time (s)")
    fig.suptitle("9. Traffic Signal Phase & Remaining Duration Timeline", fontweight="bold")
    fig.tight_layout()
    p9 = fig_dir / "09_signal_phase_timeline.png"
    fig.savefig(p9, dpi=300)
    plt.close(fig)
    saved.append(p9)

    print(f"[OK] Generated {len(saved)} figures in {fig_dir}")
    return saved


if __name__ == "__main__":
    generate_all_charts()
