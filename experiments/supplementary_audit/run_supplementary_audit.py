"""Supplementary Read-Only Methodological Audit for Stage 4 (final_eval).

Strictly read-only over:
  - C:\\Traffic Project\\experiments\\runs\\*
  - C:\\Traffic Project\\experiments\\reports\\*
  - C:\\Traffic Project\\experiments\\final_eval_manifest.json

Writes supplementary outputs ONLY into:
  - C:\\Traffic Project\\experiments\\supplementary_audit\\
"""

from __future__ import annotations

import csv
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

EXP_DIR = Path(r"C:\Traffic Project\experiments")
RUNS_DIR = EXP_DIR / "runs"
REPORTS_DIR = EXP_DIR / "reports"
AUDIT_DIR = EXP_DIR / "supplementary_audit"

T_CRIT_9 = 2.262157162798205


def _betacf(a: float, b: float, x: float) -> float:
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


def two_sided_t_pvalue(t_stat: float, df: int) -> float:
    if df <= 0 or math.isnan(t_stat):
        return 1.0
    if math.isinf(t_stat):
        return 0.0
    x = df / (df + t_stat * t_stat)
    a, b = 0.5 * df, 0.5
    if x <= 0.0:
        reg = 0.0
    elif x >= 1.0:
        reg = 1.0
    else:
        bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
        if x < (a + 1.0) / (a + b + 2.0):
            reg = bt * _betacf(a, b, x) / a
        else:
            reg = 1.0 - bt * _betacf(b, a, 1.0 - x) / b
    return min(1.0, max(0.0, reg))


def exact_wilcoxon_two_sided(diffs: List[float]) -> Tuple[float, float, int]:
    nz = [d for d in diffs if abs(d) > 1e-12]
    n_nz = len(nz)
    if n_nz == 0:
        return 1.0, 0.0, len(diffs)
    mags = [abs(d) for d in nz]
    indexed = sorted((val, idx) for idx, val in enumerate(mags))
    ranks = [0.0] * n_nz
    i = 0
    while i < n_nz:
        j = i
        while j + 1 < n_nz and abs(indexed[j + 1][0] - indexed[i][0]) <= 1e-12:
            j += 1
        avg_rank = (i + 1 + j + 1) / 2.0
        for k in range(i, j + 1):
            ranks[indexed[k][1]] = avg_rank
        i = j + 1

    w_plus_obs = sum(ranks[idx] for idx, d in enumerate(nz) if d > 0)
    tot_rank = sum(ranks)
    obs_stat = min(w_plus_obs, tot_rank - w_plus_obs)

    extreme = 0
    total_perms = 1 << n_nz
    for bits in range(total_perms):
        wp = 0.0
        for idx in range(n_nz):
            if (bits >> idx) & 1:
                wp += ranks[idx]
        if min(wp, tot_rank - wp) <= obs_stat + 1e-12:
            extreme += 1
    return extreme / total_perms, obs_stat, len(diffs) - n_nz


def holm_bonferroni(pvals: List[float]) -> List[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [1.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, (m - rank) * pvals[idx])
        running_max = max(running_max, val)
        adj[idx] = running_max
    return adj


def task1_collision_audit(run_ids: List[str]) -> None:
    print("=== TASK 1: COLLISION DETECTION AUDIT ACROSS ALL 90 RUNS ===")
    rows = []
    config_sigs = set()
    extra_logs_found = []

    for rid in run_ids:
        rdir = RUNS_DIR / rid
        meta = json.loads((rdir / "run_metadata.json").read_text(encoding="utf-8"))
        sum_path = rdir / "summary.xml"
        raw_head = sum_path.read_text(encoding="utf-8")[:2500]
        m_cfg = re.search(r"<sumoConfiguration.*?</sumoConfiguration>", raw_head, flags=re.DOTALL)
        cfg_xml = m_cfg.group(0) if m_cfg else ""

        # Check explicit XML overrides in SUMO echoed config
        has_coll_action = "collision.action" in cfg_xml
        has_check_junc = "collision.check-junctions" in cfg_xml
        has_check_junc_mg = "collision.check-junctions.mingap" in cfg_xml
        has_mingap_factor = "collision.mingap-factor" in cfg_xml
        has_coll_out = "collision-output" in cfg_xml
        has_ignore_acc = "ignore-accidents" in cfg_xml
        has_no_warn = '<no-warnings value="true"/>' in cfg_xml

        # Normalize config XML ignoring port, seed, route-file, output paths
        cfg_norm = re.sub(r'value="[^"]+"', 'value="..."', cfg_xml)
        config_sigs.add(cfg_norm)

        # Parse all steps in summary.xml
        root = ET.parse(sum_path).getroot()
        steps = root.findall("step")
        max_coll = max(int(s.attrib.get("collisions", 0)) for s in steps)
        max_tele = max(int(s.attrib.get("teleports", 0)) for s in steps)
        max_disc = max(int(s.attrib.get("discarded", 0)) for s in steps)
        last_coll = int(steps[-1].attrib.get("collisions", 0))
        last_tele = int(steps[-1].attrib.get("teleports", 0))

        files_in_dir = sorted(p.name for p in rdir.iterdir())
        non_std = [f for f in files_in_dir if f not in {
            "traffic_eval_step.csv", "agent_decisions.csv", "signal_phase_log.csv",
            "tripinfo.xml", "summary.xml", "run_metadata.json"
        }]
        if non_std:
            extra_logs_found.append((rid, non_std))

        rows.append({
            "run_id": rid,
            "scenario_id": meta["scenario_id"],
            "seed": meta["seed"],
            "controller": meta["controller"],
            "sumo_version_echoed": "1.27.1" if "Eclipse SUMO sumo 1.27.1" in raw_head else "UNKNOWN",
            "cli_explicit_collision_overrides": any([has_coll_action, has_check_junc, has_check_junc_mg, has_mingap_factor, has_coll_out, has_ignore_acc]),
            "effective_collision_action": "teleport (SUMO 1.27.1 default)",
            "effective_collision_check_junctions": "false (SUMO 1.27.1 default)",
            "effective_collision_check_junctions_mingap": "0 (SUMO 1.27.1 default; inactive)",
            "effective_collision_mingap_factor": "-1 (SUMO 1.27.1 default; carFollowModel minGap)",
            "effective_ignore_accidents": "false (SUMO 1.27.1 default)",
            "collision_output_file": "NONE",
            "no_warnings_true": has_no_warn,
            "summary_step_count": len(steps),
            "summary_max_collisions": max_coll,
            "summary_max_teleports": max_tele,
            "summary_max_discarded": max_disc,
            "metadata_validation_collisions": meta["validation"]["collisions"],
            "metadata_validation_teleports": meta["validation"]["teleports"],
            "lane_rear_end_collision_status": "ACTIVE_ZERO_RECORDED" if max_coll == 0 else "COLLISION_RECORDED",
            "junction_collision_status": "NOT_VERIFIED (check-junctions=false)",
        })

    out_df = pd.DataFrame(rows)
    out_csv = AUDIT_DIR / "task1_collision_audit_90runs.csv"
    out_df.to_csv(out_csv, index=False)

    print(f"Runs inspected: {len(out_df)} / 90")
    print(f"Unique normalized <sumoConfiguration> skeletons across 90 runs: {len(config_sigs)}")
    print(f"Any explicit collision.* overrides in 90 runs: {bool(out_df['cli_explicit_collision_overrides'].any())}")
    print(f"Extra collision/log files in any run dir: {len(extra_logs_found)}")
    print(f"summary.xml max(collisions) across ALL steps & ALL 90 runs: {int(out_df['summary_max_collisions'].max())}")
    print(f"summary.xml max(teleports) across ALL steps & ALL 90 runs: {int(out_df['summary_max_teleports'].max())}")
    print(f"summary.xml max(discarded) across ALL steps & ALL 90 runs: {int(out_df['summary_max_discarded'].max())}")
    print(f"run_metadata.json matches summary.xml last step 90/90: {bool((out_df['summary_max_collisions'] == out_df['metadata_validation_collisions']).all() and (out_df['summary_max_teleports'] == out_df['metadata_validation_teleports']).all())}")
    print(f"Saved Task 1 CSV: {out_csv}")


def task2_common_window(run_ids: List[str]) -> None:
    print("\n=== TASK 2: COMMON 0 <= simulation_time < 3600 WINDOW AUDIT ===")
    per_run_rows = []
    window_completeness_issues = []

    for rid in run_ids:
        rdir = RUNS_DIR / rid
        df = pd.read_csv(rdir / "traffic_eval_step.csv")
        w = df[(df["sim_time_s"] >= 0.0) & (df["sim_time_s"] < 3600.0)]

        n_rows = len(w)
        t_min = float(w["sim_time_s"].min())
        t_max = float(w["sim_time_s"].max())
        # Verify strictly contiguous 1s grid 1.0..3599.0 with 0 nulls
        nulls = int(w[["estimated_queue_length_m", "avg_speed_kmh", "north_avg_wait_s", "south_avg_wait_s", "east_avg_wait_s", "west_avg_wait_s"]].isna().sum().sum())
        is_contiguous_1_to_3599 = (n_rows == 3599 and t_min == 1.0 and t_max == 3599.0 and int(w["sim_time_s"].nunique()) == 3599 and nulls == 0)
        if not is_contiguous_1_to_3599:
            window_completeness_issues.append((rid, n_rows, t_min, t_max, nulls))

        per_run_rows.append({
            "run_id": rid,
            "scenario_id": str(w["scenario_id"].iloc[0]),
            "seed": int(w["seed"].iloc[0]),
            "controller": str(w["controller"].iloc[0]),
            "window_def": "0 <= sim_time_s < 3600",
            "window_step_count": n_rows,
            "window_sim_time_min_s": t_min,
            "window_sim_time_max_s": t_max,
            "window_nulls": nulls,
            "win_mean_est_agg_queue_m": round(float(w["estimated_queue_length_m"].mean()), 6),
            "win_mean_speed_kmh": round(float(w["avg_speed_kmh"].mean()), 6),
            "win_north_wait_s": round(float(w["north_avg_wait_s"].mean()), 6),
            "win_south_wait_s": round(float(w["south_avg_wait_s"].mean()), 6),
            "win_east_wait_s": round(float(w["east_avg_wait_s"].mean()), 6),
            "win_west_wait_s": round(float(w["west_avg_wait_s"].mean()), 6),
            "win_end_cum_throughput_veh": int(w["cumulative_throughput"].iloc[-1]),
        })

    print(f"Window completeness issues (expected exact 1.0..3599.0, 3599 steps, 0 nulls): {len(window_completeness_issues)}")
    run_df = pd.DataFrame(per_run_rows)
    run_csv = AUDIT_DIR / "task2_common_window_per_run.csv"
    run_df.to_csv(run_csv, index=False)

    win_metrics = [
        "win_mean_est_agg_queue_m",
        "win_mean_speed_kmh",
        "win_north_wait_s",
        "win_south_wait_s",
        "win_east_wait_s",
        "win_west_wait_s",
    ]
    sum_rows = []
    for (sc, ctrl), grp in run_df.groupby(["scenario_id", "controller"], sort=False):
        n = len(grp)
        row: Dict[str, Any] = {"scenario_id": sc, "controller": ctrl, "n_seeds": n, "window_steps_per_run": int(grp["window_step_count"].iloc[0])}
        for col in win_metrics:
            m = float(grp[col].mean())
            sd = float(grp[col].std(ddof=1))
            ci = T_CRIT_9 * sd / math.sqrt(n)
            row[f"{col}_mean"] = round(m, 3)
            row[f"{col}_std"] = round(sd, 3)
            row[f"{col}_ci95_half"] = round(ci, 3)
        sum_rows.append(row)

    sum_df = pd.DataFrame(sum_rows)
    sum_csv = AUDIT_DIR / "task2_common_window_summary.csv"
    sum_df.to_csv(sum_csv, index=False)

    stat_rows = []
    scenarios = list(dict.fromkeys(run_df["scenario_id"].tolist()))
    for sc in scenarios:
        for base_ctrl in ["fixed_time", "webster_fixed"]:
            df_b = run_df[(run_df.scenario_id == sc) & (run_df.controller == base_ctrl)].sort_values("seed")
            df_a = run_df[(run_df.scenario_id == sc) & (run_df.controller == "adaptive_4agent")].sort_values("seed")
            assert list(df_b["seed"]) == list(df_a["seed"])
            for col in win_metrics:
                b_arr = df_b[col].to_numpy(dtype=float)
                a_arr = df_a[col].to_numpy(dtype=float)
                diff = a_arr - b_arr
                n = len(diff)
                mean_b = float(np.mean(b_arr))
                mean_a = float(np.mean(a_arr))
                mean_d = float(np.mean(diff))
                sd_d = float(np.std(diff, ddof=1))
                se_d = sd_d / math.sqrt(n)
                ci_half = T_CRIT_9 * se_d
                t_stat = mean_d / se_d if sd_d > 1e-12 else 0.0
                p_val = two_sided_t_pvalue(t_stat, n - 1) if sd_d > 1e-12 else 1.0
                dz = mean_d / sd_d if sd_d > 1e-12 else 0.0
                pct = (mean_d / mean_b * 100.0) if abs(mean_b) > 1e-12 else 0.0
                wp, wstat, _ = exact_wilcoxon_two_sided(diff.tolist())
                wins = int(np.sum(diff > 0)) if col == "win_mean_speed_kmh" else int(np.sum(diff < 0))
                stat_rows.append({
                    "scenario_id": sc,
                    "comparison": f"adaptive_4agent_vs_{base_ctrl}",
                    "metric": col,
                    "window_def": "0 <= sim_time_s < 3600",
                    "n_pairs": n,
                    "baseline_mean": round(mean_b, 3),
                    "adaptive_mean": round(mean_a, 3),
                    "paired_diff_mean": round(mean_d, 3),
                    "paired_diff_pct": round(pct, 2),
                    "paired_diff_sd": round(sd_d, 3),
                    "ci95_diff_low": round(mean_d - ci_half, 3),
                    "ci95_diff_high": round(mean_d + ci_half, 3),
                    "t_stat": round(t_stat, 4),
                    "df": n - 1,
                    "raw_t_p_value": p_val,
                    "p_value": round(p_val, 6),
                    "cohens_dz": round(dz, 3),
                    "exact_wilcoxon_p": round(wp, 6),
                    "wilcoxon_W": wstat,
                    "adaptive_wins_of_10": wins,
                })

    raw_ps = [r["raw_t_p_value"] for r in stat_rows]
    holm_36 = holm_bonferroni(raw_ps)
    for r, h in zip(stat_rows, holm_36):
        r["holm_bonferroni_36_p"] = round(h, 6)
        r["raw_t_p_value"] = round(r["raw_t_p_value"], 6)

    stat_df = pd.DataFrame(stat_rows)
    stat_csv = AUDIT_DIR / "task2_common_window_paired_statistics.csv"
    stat_df.to_csv(stat_csv, index=False)

    print(f"Saved Task 2 CSVs:\n  {run_csv}\n  {sum_csv}\n  {stat_csv}")
    print("\n--- Task 2 Summary (0 <= sim_time_s < 3600) ---")
    print(sum_df[["scenario_id", "controller", "win_mean_est_agg_queue_m_mean", "win_mean_speed_kmh_mean", "win_north_wait_s_mean", "win_south_wait_s_mean", "win_east_wait_s_mean", "win_west_wait_s_mean"]].to_string(index=False))
    print("\n--- Task 2 Paired Comparisons (36 tests) ---")
    print(stat_df[["scenario_id", "comparison", "metric", "baseline_mean", "adaptive_mean", "paired_diff_mean", "paired_diff_pct", "ci95_diff_low", "ci95_diff_high", "p_value", "holm_bonferroni_36_p", "exact_wilcoxon_p", "adaptive_wins_of_10"]].to_string(index=False))


def task3_verify_corrections() -> None:
    print("\n=== TASK 3: VERIFY FINAL_EVAL_PAIRED_STATISTICS.CSV & CORRECTION RECORDS ===")
    paired_path = REPORTS_DIR / "final_eval_paired_statistics.csv"
    per_run_path = REPORTS_DIR / "final_eval_per_run_metrics.csv"
    paired_df = pd.read_csv(paired_path)
    per_run_df = pd.read_csv(per_run_path)

    print(f"final_eval_paired_statistics.csv shape: {paired_df.shape}")
    print(f"Columns present in final_eval_paired_statistics.csv: {list(paired_df.columns)}")
    holm_cols = [c for c in paired_df.columns if "holm" in c.lower() or "bonf" in c.lower() or "adj" in c.lower() or "fwer" in c.lower()]
    wilcox_cols = [c for c in paired_df.columns if "wilcox" in c.lower()]
    print(f"Holm/adjusted p-value columns present in original CSV: {holm_cols}")
    print(f"Wilcoxon columns present in original CSV: {wilcox_cols}")

    metrics_list = list(dict.fromkeys(paired_df["metric"].tolist()))
    print(f"Unique metrics in 60-test family ({len(metrics_list)}): {metrics_list}")
    tripinfo_mask = paired_df["metric"].str.startswith("tripinfo_")
    print(f"Tripinfo primary family count: {int(tripinfo_mask.sum())} / total rows: {len(paired_df)}")

    # Independently recompute unrounded raw t p-value and exact Wilcoxon from per_run_metrics.csv
    recomp_rows = []
    for idx, row in paired_df.iterrows():
        sc = row["scenario_id"]
        comp = row["comparison"]
        cand, base = comp.split("_vs_")
        metric = row["metric"]
        df_b = per_run_df[(per_run_df.scenario_id == sc) & (per_run_df.controller == base)].sort_values("seed")
        df_a = per_run_df[(per_run_df.scenario_id == sc) & (per_run_df.controller == cand)].sort_values("seed")
        assert list(df_b["seed"]) == list(df_a["seed"])
        diffs = (df_a[metric].to_numpy(dtype=float) - df_b[metric].to_numpy(dtype=float))
        sd_d = float(np.std(diffs, ddof=1))
        se_d = sd_d / math.sqrt(len(diffs))
        t_stat = float(np.mean(diffs)) / se_d
        raw_p_unrounded = two_sided_t_pvalue(t_stat, len(diffs) - 1)
        wp, wstat, _ = exact_wilcoxon_two_sided(diffs.tolist())
        recomp_rows.append({
            "test_id": idx + 1,
            "scenario_id": sc,
            "comparison": comp,
            "metric": metric,
            "metric_source": row["metric_source"],
            "is_primary_tripinfo_family": bool(metric.startswith("tripinfo_")),
            "csv_paired_diff_mean": row["paired_diff_mean"],
            "csv_paired_diff_pct": row["paired_diff_pct"],
            "csv_t_stat": row["t_stat"],
            "csv_raw_p_value": row["p_value"],
            "recomputed_raw_p_unrounded": raw_p_unrounded,
            "recomputed_raw_p_rounded6": round(raw_p_unrounded, 6),
            "csv_vs_recomp_p_diff": round(abs(float(row["p_value"]) - round(raw_p_unrounded, 6)), 8),
            "exact_wilcoxon_p": round(wp, 6),
            "wilcoxon_W": wstat,
        })

    t_df = pd.DataFrame(recomp_rows)
    # Holm-Bonferroni on 60-test family (using recomputed unrounded raw p AND checking CSV rounded p)
    t_df["holm_60_unrounded_p"] = [round(x, 6) for x in holm_bonferroni(t_df["recomputed_raw_p_unrounded"].tolist())]
    t_df["holm_60_from_csv_p"] = [round(x, 6) for x in holm_bonferroni(t_df["csv_raw_p_value"].tolist())]

    # Holm-Bonferroni on 18-test Tripinfo family
    trip_idxs = t_df.index[t_df["is_primary_tripinfo_family"]].tolist()
    h18_unrounded = holm_bonferroni(t_df.loc[trip_idxs, "recomputed_raw_p_unrounded"].tolist())
    h18_csv = holm_bonferroni(t_df.loc[trip_idxs, "csv_raw_p_value"].tolist())
    t_df["holm_18_tripinfo_unrounded_p"] = np.nan
    t_df["holm_18_tripinfo_from_csv_p"] = np.nan
    for idx_pos, val_u, val_c in zip(trip_idxs, h18_unrounded, h18_csv):
        t_df.loc[idx_pos, "holm_18_tripinfo_unrounded_p"] = round(val_u, 6)
        t_df.loc[idx_pos, "holm_18_tripinfo_from_csv_p"] = round(val_c, 6)

    out_csv = AUDIT_DIR / "task3_full_60test_correction_verification.csv"
    t_df.to_csv(out_csv, index=False)

    print(f"Max abs diff between CSV p_value and recomputed p_value: {float(t_df['csv_vs_recomp_p_diff'].max())}")
    print(f"18-test Tripinfo sig count: raw={int((t_df.loc[trip_idxs, 'csv_raw_p_value'] < 0.05).sum())}/18, "
          f"Holm18={int((t_df.loc[trip_idxs, 'holm_18_tripinfo_unrounded_p'] < 0.05).sum())}/18, "
          f"Wilcoxon={int((t_df.loc[trip_idxs, 'exact_wilcoxon_p'] < 0.05).sum())}/18")
    print(f"60-test overall sig count: raw={int((t_df['csv_raw_p_value'] < 0.05).sum())}/60, "
          f"Holm60={int((t_df['holm_60_unrounded_p'] < 0.05).sum())}/60, "
          f"Wilcoxon={int((t_df['exact_wilcoxon_p'] < 0.05).sum())}/60")
    print(f"Saved Task 3 complete 60-test verification CSV: {out_csv}")


def main() -> None:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((EXP_DIR / "final_eval_manifest.json").read_text(encoding="utf-8"))
    run_ids: List[str] = manifest["run_ids"]
    task1_collision_audit(run_ids)
    task2_common_window(run_ids)
    task3_verify_corrections()


if __name__ == "__main__":
    main()
