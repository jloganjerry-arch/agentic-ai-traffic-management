# Final Supplementary Methodological Audit Report (`final_eval`)

> [!IMPORTANT]
> **Strict Non-Interference Compliance:** Zero SUMO simulations were rerun and zero existing source files, datasets, route files, run directories (`runs/*`), original reports (`reports/*`), or figures (`figures/*`) were modified. All supplementary outputs were written exclusively to the separate directory `C:/Traffic Project/experiments/supplementary_audit/`:
> - [task1_collision_audit_90runs.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task1_collision_audit_90runs.csv)
> - [task2_common_window_per_run.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task2_common_window_per_run.csv)
> - [task2_common_window_summary.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task2_common_window_summary.csv)
> - [task2_common_window_paired_statistics.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task2_common_window_paired_statistics.csv)
> - [task3_full_60test_correction_verification.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task3_full_60test_correction_verification.csv)

---

## Task 1 — Collision-Detection Verification

### 1.1 Launch Code, Echoed SUMO Configuration & Effective Settings

Inspection of [experiment_runner.py](file:///C:/Traffic%20Project/experiments/experiment_runner.py#L445-L465) and every `<sumoConfiguration>` block embedded in the 90 `summary.xml` files confirms:
- `experiment_runner.py` launches `C:\Program Files (x86)\Eclipse\Sumo\bin\sumo.exe` (`Eclipse SUMO 1.27.1`) directly with `--net-file`, `--route-files`, `--seed`, `--step-length 1.0`, `--tripinfo-output`, `--summary-output`, `--no-step-log true`, `--duration-log.disable true`, and `--no-warnings true`. It **does not** load `config/junction_4way_sem5.sumocfg` and passes **zero** `--collision.*`, `--collision-output`, or `--ignore-accidents` CLI options.
- All 90 `summary.xml` files share an identical normalized `<sumoConfiguration>` skeleton (`1` unique skeleton across 90 runs), contain no extra collision logs in any run directory (`0` extra files), and ran strictly under **SUMO `1.27.1` built-in defaults** (verified via `sumo.exe --save-template stdout`):

| Parameter | Passed in `sumo_cmd` / `<sumoConfiguration>`? | Effective Value in All 90 Runs (SUMO `1.27.1` Default) | Methodological Implication |
| :--- | :--- | :--- | :--- |
| `collision.action` | No (default) | `"teleport"` (`collision.stoptime = 0`) | Any detected lane collision would trigger immediate teleportation and increment both `collisions` and `teleports`. |
| `collision.check-junctions` | No (default) | `"false"` | **Internal junction collision checking was DISABLED.** |
| `collision.check-junctions.mingap` | No (default) | `0` | Inactive because `collision.check-junctions = false`. |
| `collision.mingap-factor` | No (default) | `-1` | Uses carFollowModel `minGap` threshold on edges/lanes (`ignore-accidents = false` by default). |
| `collision-output` | No (default) | `""` (`NONE`) | No detailed per-collision XML event file was written. |
| `no-warnings` | Yes (`"true"`) | `"true"` | Runtime warning messages were suppressed. |

### 1.2 Source of `collisions = 0` & Step-by-Step Verification Across All 90 Runs

- **Record Source:** [experiment_runner.py](file:///C:/Traffic%20Project/experiments/experiment_runner.py#L253-L268) populates `validation.collisions` and `validation.teleports` via `_parse_summary(summary_path)` directly from **SUMO's native `--summary-output` (`summary.xml`)**, **not** a custom telemetry counter.
- **Per-Run Summary Evidence (complete 90-run table in [task1_collision_audit_90runs.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task1_collision_audit_90runs.csv)):**

| Scenario × Controller Group (`n = 10` each) | Explicit `collision.*` Overrides | Effective `check-junctions` / `action` | Total `summary.xml` Steps Checked | Max `collisions` / `teleports` / `discarded` (Any Step) | Edge Longitudinal Collision Claim | Junction-Box Collision Claim |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `balanced` × `{fixed_time, webster_fixed, adaptive_4agent}` (30 runs) | None (`0/30`) | `false` / `"teleport"` | `3,650–3,700` per run | `0` / `0` / `0` | Active (`ignore-accidents=false`), `0` recorded | **NOT VERIFIED** |
| `unequal` × `{fixed_time, webster_fixed, adaptive_4agent}` (30 runs) | None (`0/30`) | `false` / `"teleport"` | `3,658–4,447` per run | `0` / `0` / `0` | Active (`ignore-accidents=false`), `0` recorded | **NOT VERIFIED** |
| `peak_surge` × `{fixed_time, webster_fixed, adaptive_4agent}` (30 runs) | None (`0/30`) | `false` / `"teleport"` | `3,742–4,193` per run | `0` / `0` / `0` | Active (`ignore-accidents=false`), `0` recorded | **NOT VERIFIED** |

> [!WARNING]
> **Explicit Classification Required:** While **edge/lane longitudinal rear-end collision detection** was active (with `collision.action = "teleport"` and `0` collisions / `0` teleports recorded across every step of all 90 runs), **junction collision checking (`collision.check-junctions = false`) was NOT active**. Therefore, absence of physical collisions inside the intersection box is **NOT VERIFIED** by SUMO's collision detector (only signal phase mutual exclusion, `conflict_green_steps == 0`, 3s yellow, and 2s all-red clearances were verified).

---

## Task 2 — Common `0 <= simulation_time < 3600` Second Evaluation Window

Because `experiment_runner.py` invokes `traci.simulationStep()` prior to logging `step_id = 1`, `traffic_eval_step.csv` records `sim_time_s` at 1-second integers starting at `1.0 s`. Filtering strictly to `0 <= sim_time_s < 3600` yields **exact contiguous coverage `1.0 .. 3599.0 s` (`3,599` rows, `0` nulls, `0` missing steps) across all `90/90` runs**.

These common-window results exclude the heterogeneous post-`3600 s` drainage tail (`3650–4447 s` in full runs) and are kept strictly separate from the existing full-run `traffic_eval_step.csv` averages and complete-trip `tripinfo.xml` metrics.

### 2.1 Common-Window Group Summary (`0 <= sim_time_s < 3600`, `n = 10` Seeds)

Source: [task2_common_window_summary.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task2_common_window_summary.csv).

| Scenario | Controller | Est. Agg. Queue (m) | Mean Speed (km/h) | North Wait (s) | South Wait (s) | East Wait (s) | West Wait (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `balanced` | `fixed_time` | `72.816 ± 1.990` | `25.965 ± 0.264` | `4.106 ± 0.302` | `4.029 ± 0.256` | `4.147 ± 0.220` | `4.027 ± 0.225` |
| `balanced` | `webster_fixed` | `60.764 ± 4.590` | `26.969 ± 0.679` | `2.335 ± 0.272` | `2.312 ± 0.223` | `2.295 ± 0.144` | `2.344 ± 0.201` |
| `balanced` | `adaptive_4agent` | `58.300 ± 2.772` | `27.640 ± 0.463` | `2.840 ± 0.252` | `2.730 ± 0.229` | `2.830 ± 0.139` | `2.763 ± 0.099` |
| `unequal` | `fixed_time` | `265.478 ± 11.718` | `12.654 ± 0.472` | `8.562 ± 0.320` | `8.680 ± 0.213` | `3.320 ± 0.261` | `3.469 ± 0.290` |
| `unequal` | `webster_fixed` | `55.002 ± 3.911` | `28.299 ± 0.752` | `1.769 ± 0.202` | `1.779 ± 0.258` | `5.006 ± 0.383` | `4.819 ± 0.337` |
| `unequal` | `adaptive_4agent` | `80.867 ± 9.540` | `24.417 ± 1.322` | `3.087 ± 0.289` | `2.988 ± 0.308` | `3.805 ± 0.577` | `4.001 ± 0.412` |
| `peak_surge` | `fixed_time` | `310.902 ± 6.839` | `15.393 ± 0.158` | `7.994 ± 0.180` | `8.123 ± 0.180` | `4.742 ± 0.233` | `4.618 ± 0.355` |
| `peak_surge` | `webster_fixed` | `296.897 ± 14.625` | `15.872 ± 0.295` | `3.212 ± 0.043` | `3.240 ± 0.085` | `4.146 ± 0.206` | `3.819 ± 0.461` |
| `peak_surge` | `adaptive_4agent` | `278.210 ± 10.693` | `16.243 ± 0.170` | `4.477 ± 0.140` | `4.592 ± 0.114` | `3.599 ± 0.265` | `3.460 ± 0.296` |

### 2.2 Common-Window Paired Comparisons (`36` Tests = `3 Scenarios × 2 Baselines × 6 Metrics`, `df = 9`)

Source: [task2_common_window_paired_statistics.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task2_common_window_paired_statistics.csv).

| Scenario | Comparison | Metric (`0 <= t < 3600`) | Paired Diff (% Chg) | 95% CI | `t` (`dz`) | Raw `t` `p` | Holm-36 `p` | Wilcoxon `p` | Wins |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `balanced` | vs `fixed_time` | `win_mean_est_agg_queue_m` | `-14.516` (-19.94%) | `[-15.796, -13.236]` | `-25.657` (`-8.114`) | `<0.000001` | `<0.000001` | `0.001953` | `10/10` |
| `balanced` | vs `fixed_time` | `win_mean_speed_kmh` | `+1.675` (+6.45%) | `[+1.466, +1.884]` | `+18.131` (`+5.734`) | `<0.000001` | `0.000001` | `0.001953` | `10/10` |
| `balanced` | vs `fixed_time` | `win_north_wait_s` | `-1.267` (-30.85%) | `[-1.534, -0.999]` | `-10.709` (`-3.386`) | `0.000002` | `0.000032` | `0.001953` | `10/10` |
| `balanced` | vs `fixed_time` | `win_south_wait_s` | `-1.299` (-32.25%) | `[-1.452, -1.147]` | `-19.246` (`-6.086`) | `<0.000001` | `<0.000001` | `0.001953` | `10/10` |
| `balanced` | vs `fixed_time` | `win_east_wait_s` | `-1.317` (-31.76%) | `[-1.536, -1.099]` | `-13.643` (`-4.314`) | `<0.000001` | `0.000005` | `0.001953` | `10/10` |
| `balanced` | vs `fixed_time` | `win_west_wait_s` | `-1.264` (-31.39%) | `[-1.447, -1.082]` | `-15.663` (`-4.953`) | `<0.000001` | `0.000002` | `0.001953` | `10/10` |
| `balanced` | vs `webster_fixed` | `win_mean_est_agg_queue_m` | `-2.464` (-4.06%) | `[-5.202, +0.273]` | `-2.037` (`-0.644`) | `0.072147` (**NS**) | `0.072147` (**NS**) | `0.130859` (**NS**) | `7/10` |
| `balanced` | vs `webster_fixed` | `win_mean_speed_kmh` | `+0.670` (+2.49%) | `[+0.281, +1.060]` | `+3.897` (`+1.232`) | `0.003637` | `0.018508` | `0.001953` | `10/10` |
| `balanced` | vs `webster_fixed` | `win_north_wait_s` | `+0.505` (+21.63%) | `[+0.345, +0.665]` | `+7.128` (`+2.254`) | `0.000055` | `0.000660` | `0.001953` | `0/10` |
| `balanced` | vs `webster_fixed` | `win_south_wait_s` | `+0.418` (+18.07%) | `[+0.275, +0.560]` | `+6.622` (`+2.094`) | `0.000097` | `0.000871` | `0.001953` | `0/10` |
| `balanced` | vs `webster_fixed` | `win_east_wait_s` | `+0.535` (+23.30%) | `[+0.359, +0.711]` | `+6.871` (`+2.173`) | `0.000073` | `0.000730` | `0.001953` | `0/10` |
| `balanced` | vs `webster_fixed` | `win_west_wait_s` | `+0.419` (+17.89%) | `[+0.284, +0.554]` | `+7.036` (`+2.225`) | `0.000061` | `0.000669` | `0.001953` | `0/10` |
| `unequal` | vs `fixed_time` | `win_mean_est_agg_queue_m` | `-184.610` (-69.54%) | `[-193.802, -175.419]` | `-45.435` (`-14.368`) | `<0.000001` | `<0.000001` | `0.001953` | `10/10` |
| `unequal` | vs `fixed_time` | `win_mean_speed_kmh` | `+11.763` (+92.96%) | `[+10.826, +12.700]` | `+28.404` (`+8.982`) | `<0.000001` | `<0.000001` | `0.001953` | `10/10` |
| `unequal` | vs `fixed_time` | `win_north_wait_s` | `-5.475` (-63.94%) | `[-5.729, -5.220]` | `-48.664` (`-15.389`) | `<0.000001` | `<0.000001` | `0.001953` | `10/10` |
| `unequal` | vs `fixed_time` | `win_south_wait_s` | `-5.692` (-65.57%) | `[-5.948, -5.437]` | `-50.416` (`-15.943`) | `<0.000001` | `<0.000001` | `0.001953` | `10/10` |
| `unequal` | vs `fixed_time` | `win_east_wait_s` | `+0.485` (+14.60%) | `[+0.072, +0.898]` | `+2.655` (`+0.840`) | `0.026241` | `0.052482` (**NS**) | `0.019531` | `1/10` |
| `unequal` | vs `fixed_time` | `win_west_wait_s` | `+0.532` (+15.34%) | `[+0.151, +0.913]` | `+3.163` (`+1.000`) | `0.011502` | `0.034506` | `0.009766` | `1/10` |
| `unequal` | vs `webster_fixed` | `win_mean_est_agg_queue_m` | `+25.866` (+47.03%) | `[+21.006, +30.725]` | `+12.041` (`+3.808`) | `0.000001` | `0.000014` | `0.001953` | `0/10` |
| `unequal` | vs `webster_fixed` | `win_mean_speed_kmh` | `-3.882` (-13.72%) | `[-4.467, -3.298]` | `-15.023` (`-4.751`) | `<0.000001` | `0.000002` | `0.001953` | `0/10` |
| `unequal` | vs `webster_fixed` | `win_north_wait_s` | `+1.318` (+74.48%) | `[+1.209, +1.427]` | `+27.340` (`+8.646`) | `<0.000001` | `<0.000001` | `0.001953` | `0/10` |
| `unequal` | vs `webster_fixed` | `win_south_wait_s` | `+1.210` (+68.01%) | `[+1.091, +1.328]` | `+23.070` (`+7.295`) | `<0.000001` | `<0.000001` | `0.001953` | `0/10` |
| `unequal` | vs `webster_fixed` | `win_east_wait_s` | `-1.201` (-24.00%) | `[-1.623, -0.780]` | `-6.444` (`-2.038`) | `0.000119` | `0.000952` | `0.001953` | `10/10` |
| `unequal` | vs `webster_fixed` | `win_west_wait_s` | `-0.818` (-16.97%) | `[-1.069, -0.566]` | `-7.356` (`-2.326`) | `0.000043` | `0.000559` | `0.001953` | `10/10` |
| `peak_surge` | vs `fixed_time` | `win_mean_est_agg_queue_m` | `-32.692` (-10.52%) | `[-39.585, -25.798]` | `-10.728` (`-3.393`) | `0.000002` | `0.000032` | `0.001953` | `10/10` |
| `peak_surge` | vs `fixed_time` | `win_mean_speed_kmh` | `+0.849` (+5.52%) | `[+0.683, +1.016]` | `+11.544` (`+3.651`) | `0.000001` | `0.000018` | `0.001953` | `10/10` |
| `peak_surge` | vs `fixed_time` | `win_north_wait_s` | `-3.516` (-43.99%) | `[-3.693, -3.339]` | `-44.995` (`-14.229`) | `<0.000001` | `<0.000001` | `0.001953` | `10/10` |
| `peak_surge` | vs `fixed_time` | `win_south_wait_s` | `-3.531` (-43.47%) | `[-3.679, -3.382]` | `-53.717` (`-16.987`) | `<0.000001` | `<0.000001` | `0.001953` | `10/10` |
| `peak_surge` | vs `fixed_time` | `win_east_wait_s` | `-1.143` (-24.11%) | `[-1.311, -0.976]` | `-15.432` (`-4.880`) | `<0.000001` | `0.000002` | `0.001953` | `10/10` |
| `peak_surge` | vs `fixed_time` | `win_west_wait_s` | `-1.159` (-25.09%) | `[-1.379, -0.939]` | `-11.927` (`-3.772`) | `0.000001` | `0.000015` | `0.001953` | `10/10` |
| `peak_surge` | vs `webster_fixed` | `win_mean_est_agg_queue_m` | `-18.687` (-6.29%) | `[-29.165, -8.209]` | `-4.035` (`-1.276`) | `0.002953` | `0.018508` | `0.001953` | `10/10` |
| `peak_surge` | vs `webster_fixed` | `win_mean_speed_kmh` | `+0.371` (+2.34%) | `[+0.167, +0.576]` | `+4.108` (`+1.299`) | `0.002644` | `0.018508` | `0.003906` | `9/10` |
| `peak_surge` | vs `webster_fixed` | `win_north_wait_s` | `+1.266` (+39.40%) | `[+1.152, +1.379]` | `+25.162` (`+7.957`) | `<0.000001` | `<0.000001` | `0.001953` | `0/10` |
| `peak_surge` | vs `webster_fixed` | `win_south_wait_s` | `+1.352` (+41.75%) | `[+1.277, +1.428]` | `+40.560` (`+12.826`) | `<0.000001` | `<0.000001` | `0.001953` | `0/10` |
| `peak_surge` | vs `webster_fixed` | `win_east_wait_s` | `-0.547` (-13.20%) | `[-0.709, -0.385]` | `-7.622` (`-2.410`) | `0.000033` | `0.000455` | `0.001953` | `10/10` |
| `peak_surge` | vs `webster_fixed` | `win_west_wait_s` | `-0.360` (-9.42%) | `[-0.570, -0.150]` | `-3.883` (`-1.228`) | `0.003715` | `0.018508` | `0.009766` | `8/10` |

**Common-Window Findings vs. Full-Run Metrics:** All directional conclusions hold robustly on the identical `0 <= sim_time_s < 3600` demand window, and removing post-`3600 s` tail-clearance dilution makes `adaptive_4agent` gains in `peak_surge` vs `webster_fixed` even sharper (`win_mean_est_agg_queue_m` improves from `-5.53%`, `9/10` wins full-run to `-6.29%`, `10/10` wins common-window; `win_east_wait_s` and `win_west_wait_s` become statistically significant under Holm-36 and exact Wilcoxon).

---

## Task 3 — Verification of Statistical Correction Records (`final_eval_paired_statistics.csv`)

1. **Schema Inspection (`reports/final_eval_paired_statistics.csv` & [evaluate_and_plot.py](file:///C:/Traffic%20Project/experiments/evaluate_and_plot.py#L128-L325)):**
   - The original published file [final_eval_paired_statistics.csv](file:///C:/Traffic%20Project/experiments/reports/final_eval_paired_statistics.csv) (`60` data rows × `17` columns) contains **only** the unadjusted two-sided paired `t`-test `p_value` (`scenario_id, comparison, metric, metric_source, n_pairs, baseline_mean, adaptive_mean, paired_diff_mean, paired_diff_pct, paired_diff_sd, ci95_diff_low, ci95_diff_high, t_stat, df, p_value, cohens_dz, inference_valid`).
   - **Holm-Bonferroni adjusted `p`-values and exact Wilcoxon signed-rank `p`-values are NOT stored in `final_eval_paired_statistics.csv`.** Both corrections were generated solely in the supplementary audit (`supplementary_audit/task3_full_60test_correction_verification.csv`).
2. **Exact Inventory of the 60-Test Overall Family (`3` Scenarios × `2` Comparisons × `10` Metrics):**
   - Scenarios (`3`): `balanced`, `unequal`, `peak_surge`.
   - Comparisons (`2`): `adaptive_4agent_vs_fixed_time`, `adaptive_4agent_vs_webster_fixed`.
   - Complete list of all `10` metrics in the `60`-test family:
     1. `tripinfo_avg_waiting_time_s` (`tripinfo.xml` — Primary 18-test family)
     2. `tripinfo_avg_time_loss_s` (`tripinfo.xml` — Primary 18-test family)
     3. `tripinfo_avg_travel_time_s` (`tripinfo.xml` — Primary 18-test family)
     4. `step_mean_halting_count` (`traffic_eval_step.csv`)
     5. `step_mean_est_agg_queue_m` (`traffic_eval_step.csv`)
     6. `step_mean_speed_kmh` (`traffic_eval_step.csv`)
     7. `north_wait_s` (`traffic_eval_step.csv`)
     8. `south_wait_s` (`traffic_eval_step.csv`)
     9. `east_wait_s` (`traffic_eval_step.csv`)
     10. `west_wait_s` (`traffic_eval_step.csv`)
3. **Reproducibility & Concordance Verification ([task3_full_60test_correction_verification.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task3_full_60test_correction_verification.csv)):**
   - Independent Student-`t` recomputation from `final_eval_per_run_metrics.csv` matches every `p_value` in `final_eval_paired_statistics.csv` (`max abs diff = 0.0` at 6-decimal rounding).
   - **18-Test Primary `tripinfo` Family:** `15/18` tests survive both Holm-Bonferroni (`p_Holm18 <= 0.019916`) and exact two-sided Wilcoxon (`p <= 0.001953`). The `3` non-significant tests under all criteria are: `balanced vs webster_fixed` `tripinfo_avg_waiting_time_s` (`Holm18 = 0.228715`, `Wilcoxon = 0.130859`), `peak_surge vs fixed_time` `tripinfo_avg_time_loss_s` (`Holm18 = 0.251244`, `Wilcoxon = 0.105469`), and `peak_surge vs fixed_time` `tripinfo_avg_travel_time_s` (`Holm18 = 0.251244`, `Wilcoxon = 0.105469`).
   - **60-Test Overall Family:** `53/60` tests survive Holm-Bonferroni (`p_Holm60 <= 0.043814`) and exact Wilcoxon (`p <= 0.003906`). The `7` non-significant tests (identical across raw `t`, Holm-60, and Wilcoxon) are the `3` `tripinfo` tests above plus `balanced vs webster_fixed` `{step_mean_halting_count, step_mean_est_agg_queue_m}` and `peak_surge vs webster_fixed` `{east_wait_s, west_wait_s}`. *(Complete row-by-row table of all 60 tests is persisted in `task3_full_60test_correction_verification.csv`.)*

---

## Task 4 — Final Research Readiness Verdict

1. **Experimental Integrity:** **High.** Strict seed separation from pilot `[42, 43]`, `30/30` paired triplet signature equivalence (`network_sha256`, `route_sha256`, `step_length_s = 1.0`, identical 6-phase TLS structure, stopping rule), `0` missing files across `90` runs, and exact vehicle conservation (`2,400` / `2,600` completed trips, `0` teleports).
2. **Statistical Reliability:** **High, subject to supplementary correction artifact citation.** Raw paired `t`-tests in `final_eval_paired_statistics.csv` are 100% numerically reproducible from raw metadata, and supplementary `task3_full_60test_correction_verification.csv` establishes 100% significance agreement (`15/18` Tripinfo; `53/60` overall) under Holm-Bonferroni and exact Wilcoxon signed-rank tests. However, `final_eval_paired_statistics.csv` itself contains only unadjusted `p_value`, so the manuscript must either include/cite the supplementary audit correction table or explicitly document the post-hoc correction.
3. **Collision-Detection Verification:** **Partial (`NOT VERIFIED` inside junctions).** Native SUMO `summary.xml` confirms `0` lane-level rear-end collisions and `0` teleports across all steps of all 90 runs under `collision.action = "teleport"`, `ignore-accidents = false`, and `collision.mingap-factor = -1`, **but** `collision.check-junctions` defaulted to `false`, leaving internal intersection collisions **NOT VERIFIED**.
4. **Common-Window Robustness (`0 <= sim_time_s < 3600`):** **Confirmed.** Across exact `1.0..3599.0 s` (`3,599` steps per run), all core findings persist and non-stationary `peak_surge` queue/speed/E-W waiting advantages over `webster_fixed` strengthen once post-`3600 s` tail clearance is excluded.
5. **Remaining Academic Limitations:** (a) No physical ESP32 hardware validation; (b) No live weather sensing or weather-adaptive actuation; (c) Single validated 4-way standard passenger-car intersection (no heterogeneous Indian traffic / PCU / Semester 6 scope); (d) `estimated_queue_length_m` is a halted-vehicle spatial spacing aggregate, not a physical loop detector measurement; (e) Heuristic Semester 5 adaptive control underperforms scenario-calibrated Webster fixed timing under stationary `unequal` demand (`+45.39%` wait); (f) Internal junction collision checking was disabled by SUMO default (`check-junctions = false`).
6. **Safe Claims for the Journal:**
   - Verified reproducibility across 90 paired SUMO 1.27.1 runs (`3` scenarios × `3` controllers × `10` seeds) on the remediated 4-way passenger-car intersection, with `0` teleports and `0` SUMO-recorded lane-level longitudinal collisions (`summary.xml`).
   - Substantial statistically significant improvements of `adaptive_4agent` over uncalibrated static `fixed_time` (`35s/35s`) in balanced and asymmetric waiting time (`-19.46%` and `-71.23%`) and surge waiting time (`-13.31%`).
   - Significant superiority of `adaptive_4agent` over calibrated `webster_fixed` during non-stationary `peak_surge` across trip waiting (`-6.68%`), time loss (`-10.80%`), travel time (`-8.39%`), and common-window `[0, 3600)` queue spacing (`-6.29%`), alongside lower `balanced` time loss (`-6.58%`) and travel time (`-2.93%`).
   - Honest finding that calibrated `webster_fixed` outperforms heuristic `adaptive_4agent` under stationary directional imbalance (`unequal`).
7. **Claims That Must NOT Be Made:**
   - Do **not** claim physical ESP32 hardware verification, live weather-adaptive actuation, or heterogeneous Indian/PCU traffic evaluation.
   - Do **not** claim universal superiority over calibrated fixed timing (contradicted by `unequal`) or statistically significant `balanced` waiting-time (`p = 0.076`) or `peak_surge` time-loss (`p = 0.126`) differences vs `fixed_time`.
   - Do **not** claim SUMO verified zero internal-junction collisions (`collision.check-junctions = false`).
   - Do **not** claim `estimated_queue_length_m` is a physical detector measurement, or claim that `final_eval_paired_statistics.csv` itself stores Holm/Wilcoxon columns.

### Final Recommendation

**`PASS WITH DOCUMENTED CAVEATS`**
