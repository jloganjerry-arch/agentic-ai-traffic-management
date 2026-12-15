"""Evaluate Stage 4 SUMO experiment runs with strict pairing fairness,
separated metric tables (tripinfo / step / phase), 95% CIs, paired t-tests,
Cohen's dz effect sizes, and genuine matplotlib visualizations.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


EXPERIMENTS_DIR = Path(r"C:\Traffic Project\experiments")
RUNS_DIR = EXPERIMENTS_DIR / "runs"
REPORTS_DIR = EXPERIMENTS_DIR / "reports"
FIGURES_ROOT = EXPERIMENTS_DIR / "figures"

CONTROLLER_LABELS = {
    "fixed_time": "Fixed-Time (35s/35s)",
    "webster_fixed": "Webster-Calibrated Fixed",
    "adaptive_4agent": "4-Agent Adaptive (Sem 5)",
}
CONTROLLER_COLORS = {
    "fixed_time": "#5b7083",
    "webster_fixed": "#d97706",
    "adaptive_4agent": "#1f77b4",
}

# Two-sided 95% Student-t critical values t_{0.975, df}
T_CRIT_95 = {
    1: 12.7062047364,
    2: 4.3026527299,
    3: 3.1824463053,
    4: 2.7764451052,
    5: 2.5705818366,
    6: 2.4469118488,
    7: 2.3646242510,
    8: 2.3060041350,
    9: 2.2621571627,
    10: 2.2281388520,
    11: 2.2009851601,
    12: 2.1788128297,
    14: 2.1447866879,
    19: 2.0930240544,
    29: 2.0452296421,
}


def _t_critical_95(df: int) -> float:
    if df <= 0:
        return 0.0
    if df in T_CRIT_95:
        return T_CRIT_95[df]
    return 1.959964 + 2.37 / df


def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for incomplete beta I_x(a, b) (Numerical Recipes)."""
    max_iter = 200
    eps = 3e-12
    fpmin = 1e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _reg_inc_beta(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def two_sided_t_pvalue(t_stat: float, df: int) -> float:
    if df <= 0 or math.isnan(t_stat):
        return 1.0
    if math.isinf(t_stat):
        return 0.0
    x = df / (df + t_stat * t_stat)
    return min(1.0, max(0.0, _reg_inc_beta(0.5 * df, 0.5, x)))


def paired_statistics(base_vals: np.ndarray, adap_vals: np.ndarray) -> Dict[str, Any]:
    n = len(base_vals)
    diff = adap_vals - base_vals  # negative means adaptive reduced delay/queue
    mean_b = float(np.mean(base_vals))
    mean_a = float(np.mean(adap_vals))
    mean_d = float(np.mean(diff))
    sd_d = float(np.std(diff, ddof=1)) if n > 1 else 0.0
    se_d = sd_d / math.sqrt(n) if n > 1 else 0.0
    t_crit = _t_critical_95(n - 1) if n > 1 else 0.0
    ci_half = t_crit * se_d

    if sd_d > 1e-12 and n > 1:
        t_stat = mean_d / se_d
        p_val = two_sided_t_pvalue(t_stat, n - 1)
        cohens_dz = mean_d / sd_d
    else:
        t_stat = 0.0 if abs(mean_d) <= 1e-12 else math.copysign(float("inf"), mean_d)
        p_val = 1.0 if abs(mean_d) <= 1e-12 else 0.0
        cohens_dz = 0.0

    pct_change = (mean_d / mean_b * 100.0) if abs(mean_b) > 1e-12 else 0.0
    return {
        "n_pairs": n,
        "baseline_mean": round(mean_b, 3),
        "adaptive_mean": round(mean_a, 3),
        "paired_diff_mean": round(mean_d, 3),
        "paired_diff_pct": round(pct_change, 2),
        "paired_diff_sd": round(sd_d, 3),
        "ci95_diff_low": round(mean_d - ci_half, 3),
        "ci95_diff_high": round(mean_d + ci_half, 3),
        "t_stat": round(t_stat, 4) if math.isfinite(t_stat) else str(t_stat),
        "df": n - 1,
        "p_value": round(p_val, 6),
        "cohens_dz": round(cohens_dz, 3),
        "inference_valid": n >= 5,
    }


def evaluate_batch(batch_tag: str) -> None:
    manifest_path = EXPERIMENTS_DIR / f"{batch_tag}_manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    run_ids: List[str] = manifest["run_ids"]
    expected_ctrls = set(manifest.get("controllers") or ["fixed_time", "adaptive_4agent"])

    records: List[Dict[str, Any]] = []
    pair_fairness: Dict[Tuple[str, int], Dict[str, str]] = {}

    for run_id in run_ids:
        rdir = RUNS_DIR / run_id
        meta = json.loads((rdir / "run_metadata.json").read_text(encoding="utf-8"))
        val = meta["validation"]
        if (
            val["null_values"] != 0
            or val["duplicate_steps"] != 0
            or not val["conservation_passed"]
            or not val["mutual_exclusion_passed"]
            or not val["yellow_3s_verified"]
            or not val["allred_2s_verified"]
        ):
            raise RuntimeError(f"Run failed integrity verification: {run_id} -> {val}")

        fc = meta["fairness_config"]
        sum_stats = meta["summary_output_stats"]
        pair_key = (meta["scenario_id"], int(meta["seed"]))
        pair_fairness.setdefault(pair_key, {})[meta["controller"]] = json.dumps(
            {
                "network_sha256": fc["network_sha256"],
                "route_sha256": fc["route_sha256"],
                "step_length_s": fc["step_length_s"],
                "total_loaded": sum_stats["total_loaded"],
                "stopping_policy": fc["stopping_policy"],
            },
            sort_keys=True,
        )

        k = meta["kpis"]
        pa = k["per_approach_mean_wait_s"]
        records.append(
            {
                "run_id": run_id,
                "scenario_id": meta["scenario_id"],
                "seed": int(meta["seed"]),
                "controller": meta["controller"],
                # Trip-level metrics (tripinfo.xml)
                "tripinfo_completed_trips": k["tripinfo_completed_trips"],
                "tripinfo_avg_waiting_time_s": k["tripinfo_avg_waiting_time_s"],
                "tripinfo_avg_time_loss_s": k["tripinfo_avg_time_loss_s"],
                "tripinfo_avg_travel_time_s": k["tripinfo_avg_travel_time_s"],
                # Step-level metrics (traffic_eval_step.csv)
                "step_mean_waiting_time_s": k["step_mean_waiting_time_s"],
                "step_mean_time_loss_s": k["step_mean_time_loss_s"],
                "step_mean_halting_count": k["step_mean_halting_count"],
                "step_mean_est_agg_queue_m": k["step_mean_est_queue_length_m"],
                "step_mean_speed_kmh": k["step_mean_speed_kmh"],
                "step_throughput_veh": k["total_throughput_veh"],
                "north_wait_s": pa["north"],
                "south_wait_s": pa["south"],
                "east_wait_s": pa["east"],
                "west_wait_s": pa["west"],
                # Realized phase metrics (signal_phase_log.csv)
                "phase_mean_realized_green_ns_s": k["mean_realized_green_ns_s"],
                "phase_mean_realized_green_ew_s": k["mean_realized_green_ew_s"],
                "phase_completed_count": k["completed_phase_count"],
                "teleports": val["teleports"],
                "config_hash": fc["config_hash"][:16],
            }
        )

    # Verify strict pairing fairness across matching seeds
    for pair_key, ctrl_map in pair_fairness.items():
        if set(ctrl_map.keys()) != expected_ctrls:
            raise RuntimeError(f"Unpaired controllers for {pair_key}: {list(ctrl_map.keys())}")
        if len(set(ctrl_map.values())) != 1:
            raise RuntimeError(f"Fairness lock mismatch for {pair_key}: {ctrl_map}")

    df = pd.DataFrame(records)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    fig_dir = FIGURES_ROOT / batch_tag
    fig_dir.mkdir(parents=True, exist_ok=True)

    per_run_csv = REPORTS_DIR / f"{batch_tag}_per_run_metrics.csv"
    df.to_csv(per_run_csv, index=False)

    # Grouped summary with mean, std, and 95% CI
    metric_cols = [
        "tripinfo_avg_waiting_time_s",
        "tripinfo_avg_time_loss_s",
        "tripinfo_avg_travel_time_s",
        "step_mean_waiting_time_s",
        "step_mean_time_loss_s",
        "step_mean_halting_count",
        "step_mean_est_agg_queue_m",
        "step_mean_speed_kmh",
        "step_throughput_veh",
        "phase_mean_realized_green_ns_s",
        "phase_mean_realized_green_ew_s",
        "north_wait_s",
        "south_wait_s",
        "east_wait_s",
        "west_wait_s",
    ]
    summary_rows: List[Dict[str, Any]] = []
    for (sc, ctrl), grp in df.groupby(["scenario_id", "controller"], sort=False):
        n = len(grp)
        t_crit = _t_critical_95(n - 1) if n > 1 else 0.0
        row: Dict[str, Any] = {"scenario_id": sc, "controller": ctrl, "n_seeds": n}
        for col in metric_cols:
            m = float(grp[col].mean())
            sd = float(grp[col].std(ddof=1)) if n > 1 else 0.0
            ci = t_crit * (sd / math.sqrt(n)) if n > 1 else 0.0
            row[f"{col}_mean"] = round(m, 3)
            row[f"{col}_std"] = round(sd, 3)
            row[f"{col}_ci95_half"] = round(ci, 3)
        summary_rows.append(row)

    summary_df = pd.DataFrame(summary_rows)
    summary_csv = REPORTS_DIR / f"{batch_tag}_comparison_summary.csv"
    summary_df.to_csv(summary_csv, index=False)

    # Paired statistical tests (adaptive_4agent vs each baseline controller per scenario)
    baselines = [c for c in ["fixed_time", "webster_fixed"] if c in set(df["controller"])]
    stat_metrics = [
        ("tripinfo_avg_waiting_time_s", "tripinfo.xml"),
        ("tripinfo_avg_time_loss_s", "tripinfo.xml"),
        ("tripinfo_avg_travel_time_s", "tripinfo.xml"),
        ("step_mean_halting_count", "traffic_eval_step.csv"),
        ("step_mean_est_agg_queue_m", "traffic_eval_step.csv"),
        ("step_mean_speed_kmh", "traffic_eval_step.csv"),
        ("north_wait_s", "traffic_eval_step.csv"),
        ("south_wait_s", "traffic_eval_step.csv"),
        ("east_wait_s", "traffic_eval_step.csv"),
        ("west_wait_s", "traffic_eval_step.csv"),
    ]
    stat_rows: List[Dict[str, Any]] = []
    scenarios = list(dict.fromkeys(df["scenario_id"].tolist()))
    for sc in scenarios:
        for base_ctrl in baselines:
            df_b = df[(df.scenario_id == sc) & (df.controller == base_ctrl)].sort_values("seed")
            df_a = df[(df.scenario_id == sc) & (df.controller == "adaptive_4agent")].sort_values("seed")
            assert list(df_b["seed"]) == list(df_a["seed"]), f"Seed alignment error in {sc}"
            for col, src_file in stat_metrics:
                st = paired_statistics(df_b[col].to_numpy(dtype=float), df_a[col].to_numpy(dtype=float))
                stat_rows.append(
                    {
                        "scenario_id": sc,
                        "comparison": f"adaptive_4agent_vs_{base_ctrl}",
                        "metric": col,
                        "metric_source": src_file,
                        **st,
                    }
                )

    stats_df = pd.DataFrame(stat_rows)
    stats_csv = REPORTS_DIR / f"{batch_tag}_paired_statistics.csv"
    stats_df.to_csv(stats_csv, index=False)

    # Figures
    plt.style.use("seaborn-v0_8-whitegrid")
    active_ctrls = [c for c in ["fixed_time", "webster_fixed", "adaptive_4agent"] if c in set(df["controller"])]
    n_c = len(active_ctrls)
    bar_w = min(0.28, 0.78 / max(1, n_c))

    # Plot 1: Tripinfo Waiting Time, Time Loss, Travel Time
    kpis_p1 = [
        ("tripinfo_avg_waiting_time_s", "Tripinfo Mean Waiting Time (s)"),
        ("tripinfo_avg_time_loss_s", "Tripinfo Mean Time Loss (s)"),
        ("tripinfo_avg_travel_time_s", "Tripinfo Mean Travel Time (s)"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.6), dpi=160)
    x = np.arange(len(scenarios))
    for ax, (col, ylabel) in zip(axes, kpis_p1):
        for ci_idx, ctrl in enumerate(active_ctrls):
            offset = (ci_idx - (n_c - 1) / 2.0) * bar_w
            vals, errs = [], []
            for s in scenarios:
                sub = df[(df.scenario_id == s) & (df.controller == ctrl)][col]
                vals.append(float(sub.mean()))
                errs.append(float(sub.std(ddof=1)) if len(sub) > 1 else 0.0)
            bars = ax.bar(
                x + offset,
                vals,
                bar_w,
                yerr=errs,
                capsize=3,
                label=CONTROLLER_LABELS.get(ctrl, ctrl),
                color=CONTROLLER_COLORS.get(ctrl, "#333333"),
            )
            for rect, err_v in zip(bars, errs):
                h = rect.get_height()
                ax.annotate(f"{h:.2f}", (rect.get_x() + rect.get_width() / 2, h + err_v), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7.5)
        ax.set_xticks(x)
        ax.set_xticklabels([s.replace("_", " ").title() for s in scenarios])
        ax.set_ylabel(ylabel)
        ax.set_title(ylabel)
    axes[0].legend(loc="best", frameon=True, fontsize=8)
    fig.suptitle(f"Stage 4 ({batch_tag}): Trip-Level Delay & Travel Time (tripinfo.xml)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(fig_dir / f"{batch_tag}_waiting_travel_timeloss.png")
    plt.close(fig)

    # Plot 2: Per-Approach Step Waiting Time
    approaches = [("north_wait_s", "North"), ("south_wait_s", "South"), ("east_wait_s", "East"), ("west_wait_s", "West")]
    fig, axes = plt.subplots(1, len(scenarios), figsize=(5.2 * len(scenarios), 4.3), dpi=160, squeeze=False)
    ax_x = np.arange(len(approaches))
    for ax, sc in zip(axes[0], scenarios):
        for ci_idx, ctrl in enumerate(active_ctrls):
            offset = (ci_idx - (n_c - 1) / 2.0) * bar_w
            vals = [float(df[(df.scenario_id == sc) & (df.controller == ctrl)][c].mean()) for c, _ in approaches]
            ax.bar(ax_x + offset, vals, bar_w, label=CONTROLLER_LABELS.get(ctrl, ctrl), color=CONTROLLER_COLORS.get(ctrl, "#333333"))
        ax.set_xticks(ax_x)
        ax.set_xticklabels([lbl for _, lbl in approaches])
        ax.set_ylabel("Step Mean Waiting Time (s)")
        ax.set_title(sc.replace("_", " ").title())
        ax.legend(fontsize=7.5)
    fig.suptitle(f"Stage 4 ({batch_tag}): Per-Approach Waiting Time (traffic_eval_step.csv)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(fig_dir / f"{batch_tag}_per_approach_waiting.png")
    plt.close(fig)

    # Plot 3: Paired Time-Series Profile (first scenario & first seed)
    sc0 = scenarios[0]
    seed0 = int(df[df.scenario_id == sc0]["seed"].min())
    fig, axes = plt.subplots(3, 1, figsize=(11, 7.6), dpi=160, sharex=True)
    for ctrl in active_ctrls:
        step_df = pd.read_csv(RUNS_DIR / f"{batch_tag}__{sc0}__seed{seed0}__{ctrl}" / "traffic_eval_step.csv")
        col_c = CONTROLLER_COLORS.get(ctrl, "#333333")
        lbl_c = CONTROLLER_LABELS.get(ctrl, ctrl)
        axes[0].plot(step_df["sim_time_s"], step_df["avg_waiting_time_s"].rolling(30, min_periods=1).mean(), label=lbl_c, color=col_c, linewidth=1.3)
        axes[1].plot(step_df["sim_time_s"], step_df["estimated_queue_length_m"].rolling(30, min_periods=1).mean(), label=lbl_c, color=col_c, linewidth=1.3)
        axes[2].plot(step_df["sim_time_s"], step_df["realized_green_s"], label=lbl_c, color=col_c, linewidth=1.2)
    axes[0].set_ylabel("Avg Waiting (s)")
    axes[0].set_title(f"Paired Time-Series ({sc0}, seed={seed0})")
    axes[0].legend(loc="upper right", fontsize=8)
    axes[1].set_ylabel("Est. Agg. Queue (m)")
    axes[2].set_ylabel("Realized Green (s)")
    axes[2].set_xlabel("Simulation Time (s)")
    fig.tight_layout()
    fig.savefig(fig_dir / f"{batch_tag}_timeseries_profile.png")
    plt.close(fig)

    # Plot 4: Realized Green Duration Distribution
    phase_dfs = [pd.read_csv(RUNS_DIR / rid / "signal_phase_log.csv") for rid in run_ids]
    all_phases = pd.concat(phase_dfs, ignore_index=True)
    greens = all_phases[all_phases["phase_label"].isin(["NS_GREEN", "EW_GREEN"])]

    fig, ax = plt.subplots(figsize=(max(7.5, 2.2 * n_c * 2), 4.3), dpi=160)
    box_data, box_labels = [], []
    for ctrl in active_ctrls:
        for plbl, short in (("NS_GREEN", "NS"), ("EW_GREEN", "EW")):
            box_data.append(greens[(greens.controller == ctrl) & (greens.phase_label == plbl)]["realized_duration_s"].values)
            box_labels.append(f"{ctrl.replace('_4agent','').replace('_fixed','_w')}\n{short}")
    ax.boxplot(box_data, tick_labels=box_labels)
    ax.set_ylabel("Realized Green Phase Duration (s)")
    ax.set_title(f"Stage 4 ({batch_tag}): Realized Signal Green Durations (signal_phase_log.csv)")
    fig.tight_layout()
    fig.savefig(fig_dir / f"{batch_tag}_phase_duration_distribution.png")
    plt.close(fig)

    print(f"Saved per-run CSV:     {per_run_csv}")
    print(f"Saved summary CSV:     {summary_csv}")
    print(f"Saved paired stats:    {stats_csv}")
    print(f"Saved figures dir:     {fig_dir}")
    print("\n--- Paired Statistics ---")
    print(stats_df[["scenario_id", "comparison", "metric", "baseline_mean", "adaptive_mean", "paired_diff_mean", "paired_diff_pct", "ci95_diff_low", "ci95_diff_high", "p_value", "cohens_dz", "inference_valid"]].to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate and plot Stage 4 experiment runs.")
    parser.add_argument("--batch-tag", default="pilot")
    args = parser.parse_args()
    evaluate_batch(args.batch_tag)
