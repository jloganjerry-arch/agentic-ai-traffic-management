# Numerical & Methodological Consistency Audit — Version 2

**Audited Sources (Read-Only):**
- [final_eval_manifest.json](file:///C:/Traffic%20Project/experiments/final_eval_manifest.json)
- [final_eval_per_run_metrics.csv](file:///C:/Traffic%20Project/experiments/reports/final_eval_per_run_metrics.csv) (`90` runs: `3` scenarios × `3` controllers × `10` paired seeds `[101..1010]`)
- [final_eval_comparison_summary.csv](file:///C:/Traffic%20Project/experiments/reports/final_eval_comparison_summary.csv) (`9` group summaries)
- [final_eval_paired_statistics.csv](file:///C:/Traffic%20Project/experiments/reports/final_eval_paired_statistics.csv) (`60` paired tests; **unadjusted parametric `p_value` only**)
- [task2_common_window_per_run.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task2_common_window_per_run.csv), [task2_common_window_summary.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task2_common_window_summary.csv), [task2_common_window_paired_statistics.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task2_common_window_paired_statistics.csv) (`36` common-window `[0, 3600) s` tests)
- [task3_full_60test_correction_verification.csv](file:///C:/Traffic%20Project/experiments/supplementary_audit/task3_full_60test_correction_verification.csv) (`18` Holm-18, `60` Holm-60, and `60` exact Wilcoxon tests)
- Calibration & Experiment Code: [experiment_runner.py](file:///C:/Traffic%20Project/experiments/experiment_runner.py), [calibrate_webster.py](file:///C:/Users/jloga/.gemini/antigravity/brain/1c887195-dbc4-470e-8a02-2354e35ed180/scratch/calibrate_webster.py), [solve_webster_constrained.py](file:///C:/Users/jloga/.gemini/antigravity/brain/1c887195-dbc4-470e-8a02-2354e35ed180/scratch/solve_webster_constrained.py), [signal_optimization_agent.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/agents/signal_optimization_agent.py), [supervisor_agent.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/agents/supervisor_agent.py), [verify_stage3_mosquitto.py](file:///C:/Users/jloga/.gemini/antigravity/brain/1c887195-dbc4-470e-8a02-2354e35ed180/scratch/verify_stage3_mosquitto.py)

---

## 1. Independent Statistical Verification Summary

Recomputing every mean, standard deviation, mean paired difference, 95% confidence interval (`df = 9`, `t_{0.025,9} = 2.262157`), paired `t`-statistic, Cohen's `d_z`, and two-sided `p`-value directly from run-level records confirms:
- **Full 60-test family (`final_eval_per_run_metrics.csv` vs. `final_eval_paired_statistics.csv`):** Max absolute discrepancy across all `60 × 6 = 360` verified cells = **`0.0005`** (`unequal`, `adaptive_4agent_vs_webster_fixed`, `tripinfo_avg_travel_time_s`, `baseline_mean`: unrounded `51.0355` vs. CSV `51.035`), solely due to 3-decimal CSV rounding.
- **Common-window 36-test family (`task2_common_window_per_run.csv` vs. `task2_common_window_paired_statistics.csv`):** Max absolute discrepancy across all `36 × 6` cells = **`0.000499`** (`peak_surge`, `adaptive_4agent_vs_fixed_time`, `win_mean_speed_kmh`, `paired_diff_mean`: unrounded `0.849499` vs. CSV `0.849`).
- **Holm-Bonferroni & Exact Wilcoxon Family Concordance (`task3_full_60test_correction_verification.csv`):**
  - **18-Test Primary Complete-Trip (`tripinfo.xml`) Family:** `15/18` statistically significant under `Holm-18` (`p_Holm18 <= 0.019916` unrounded; `0.019915` CSV-derived) and exact Wilcoxon (`p <= 0.001953`). The `3` non-significant primary tests are identical across raw `t`, `Holm-18`, and Wilcoxon (`balanced vs webster_fixed` Trip Wait `p = 0.076238`, `Holm-18 = 0.228715`, Wilcoxon `0.130859`; `peak_surge vs fixed_time` Trip Time Loss `p = 0.126258`, `Holm-18 = 0.251245`, Wilcoxon `0.105469`; `peak_surge vs fixed_time` Trip Travel Time `p = 0.125622`, `Holm-18 = 0.251245`, Wilcoxon `0.105469`).
  - **60-Test Overall Audit Family:** `53/60` tests significant under `Holm-60` and exact Wilcoxon (`7/60` non-significant).
  - **36-Test Common-Window `[0, 3600) s` Family:** `34/36` significant under `Holm-36` (`balanced vs webster_fixed` queue proxy NS at `Holm-36 = 0.072147`, and `unequal vs fixed_time` `win_east_wait_s` has raw `p = 0.026241` / exact Wilcoxon `0.019531` / `Holm-36 = 0.052482` NS), while `35/36` have exact Wilcoxon `p < 0.05`.

---

## 2. Exact Verification of TABLE I (All 18 Primary `tripinfo.xml` Comparisons, `n = 10`, `df = 9`)

Values read directly from `final_eval_paired_statistics.csv` and `task3_full_60test_correction_verification.csv` (`holm_18_tripinfo_unrounded_p` and `exact_wilcoxon_p`):

| Scenario | Baseline (`B`) | Metric | `B` Mean → `Adapt` Mean | Diff (`% Chg`) | 95% CI of Diff | `t` (`dz`) | Raw `p` | `Holm-18 p` | Wilcoxon `p` |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `balanced` | `fixed_time` | Trip Wait (s) | 15.186 → 12.231 | -2.955 (-19.46%) | [-3.230, -2.680] | -24.3067 (-7.686) | <1e-6 (`1.62e-9`) | <1e-6 (`0.0`) | 0.001953 |
| `balanced` | `fixed_time` | Trip Loss (s) | 25.149 → 21.972 | -3.177 (-12.63%) | [-3.587, -2.767] | -17.5304 (-5.544) | <1e-6 (`2.89e-8`) | <1e-6 (`0.0`) | 0.001953 |
| `balanced` | `fixed_time` | Trip Travel (s) | 54.476 → 51.300 | -3.176 (-5.83%) | [-3.584, -2.768] | -17.6152 (-5.570) | <1e-6 (`2.77e-8`) | <1e-6 (`0.0`) | 0.001953 |
| `balanced` | `webster_fixed` | Trip Wait (s) | 12.719 → 12.231 | -0.489 (-3.84%) | [-1.041, +0.063] | -2.0026 (-0.633) | 0.076238 (NS) | 0.228715 (NS) | 0.130859 (NS) |
| `balanced` | `webster_fixed` | Trip Loss (s) | 23.520 → 21.972 | -1.548 (-6.58%) | [-2.460, -0.635] | -3.8373 (-1.213) | 0.003983 | 0.019916 | 0.001953 |
| `balanced` | `webster_fixed` | Trip Travel (s) | 52.846 → 51.300 | -1.546 (-2.93%) | [-2.458, -0.633] | -3.8324 (-1.212) | 0.004013 | 0.019916 | 0.001953 |
| `unequal` | `fixed_time` | Trip Wait (s) | 59.333 → 17.070 | -42.263 (-71.23%) | [-44.271, -40.255] | -47.6080 (-15.055) | <1e-6 (`3.99e-12`) | <1e-6 (`0.0`) | 0.001953 |
| `unequal` | `fixed_time` | Trip Loss (s) | 91.162 → 30.833 | -60.329 (-66.18%) | [-63.699, -56.958] | -40.4879 (-12.803) | <1e-6 (`1.70e-11`) | <1e-6 (`0.0`) | 0.001953 |
| `unequal` | `fixed_time` | Trip Travel (s) | 120.497 → 60.169 | -60.328 (-50.07%) | [-63.703, -56.953] | -40.4328 (-12.786) | <1e-6 (`1.72e-11`) | <1e-6 (`0.0`) | 0.001953 |
| `unequal` | `webster_fixed` | Trip Wait (s) | 11.741 → 17.070 | +5.329 (+45.39%) | [+4.320, +6.338] | +11.9512 (+3.779) | 0.000001 | 0.000009 | 0.001953 |
| `unequal` | `webster_fixed` | Trip Loss (s) | 21.702 → 30.833 | +9.131 (+42.08%) | [+7.240, +11.023] | +10.9214 (+3.454) | 0.000002 | 0.000017 | 0.001953 |
| `unequal` | `webster_fixed` | Trip Travel (s) | 51.035 → 60.169 | +9.133 (+17.90%) | [+7.240, +11.027] | +10.9094 (+3.450) | 0.000002 | 0.000017 | 0.001953 |
| `peak_surge` | `fixed_time` | Trip Wait (s) | 60.737 → 52.654 | -8.083 (-13.31%) | [-9.522, -6.644] | -12.7082 (-4.019) | <1e-6 (`4.72e-7`) | 0.000006 | 0.001953 |
| `peak_surge` | `fixed_time` | Trip Loss (s) | 92.629 → 91.048 | -1.581 (-1.71%) | [-3.703, +0.541] | -1.6851 (-0.533) | 0.126258 (NS) | 0.251245 (NS) | 0.105469 (NS) |
| `peak_surge` | `fixed_time` | Trip Travel (s) | 121.957 → 120.372 | -1.584 (-1.30%) | [-3.707, +0.538] | -1.6883 (-0.534) | 0.125622 (NS) | 0.251245 (NS) | 0.105469 (NS) |
| `peak_surge` | `webster_fixed` | Trip Wait (s) | 56.426 → 52.654 | -3.772 (-6.68%) | [-5.738, -1.805] | -4.3379 (-1.372) | 0.001883 | 0.011299 | 0.001953 |
| `peak_surge` | `webster_fixed` | Trip Loss (s) | 102.077 → 91.048 | -11.029 (-10.80%) | [-14.120, -7.938] | -8.0715 (-2.552) | 0.000021 | 0.000165 | 0.001953 |
| `peak_surge` | `webster_fixed` | Trip Travel (s) | 131.401 → 120.372 | -11.029 (-8.39%) | [-14.119, -7.939] | -8.0737 (-2.553) | 0.000021 | 0.000165 | 0.001953 |

*(Note: `task3_full_60test_correction_verification.csv` also logs `holm_18_tripinfo_from_csv_p` computed from 6-decimal rounded CSV p-values; minor 1e-6 differences exist on `0.228714`, `0.019915`, `0.251244`, `0.011298`, `0.011e-3`, `2.0e-5`, `0.0`, and `0.000168`. The manuscript reports the exact unrounded-derived `holm_18_tripinfo_unrounded_p` values and notes the CSV provenance cleanly.)*

---

## 3. Code & Equation Discrepancy Resolved in Version 2
- **Equation (4) Upper Bound:** `signal_optimization_agent.py` line 49 uses `max(15, min(75, int(15 + 50 * final_score)))` while `experiment_runner.py` lines 82–83 & 646/650 instantiate `GLIDE_MIN_GREEN_S = 15`, `GLIDE_MAX_GREEN_S = 65`. Because `final_score <= 1.0`, `int(15 + 50 * final_score)` is mathematically bounded above by `65 s`, and GLIDE execution strictly clamps active green to `[15, 65] s`. **v1 mistakenly wrote `min(75, ...)` in Eq. (4).** **v2 corrects Eq. (4) to `min(65, ...)`** and clearly distinguishes Supervisor authorization bounds `[10, 90] s` (`supervisor_agent.py` lines 323–324) from runtime instantiation bounds `[15, 65] s`.
- **Webster Baseline Script Inspection (`solve_webster_constrained.py` & `calibrate_webster.py`):** Confirmed exact two-term delay objective, exhaustive `[15, 65]²` integer search under `X < 0.99`, unopposed SUMO discharge `2,940 veh/h`, assumed permissive left-turn impedance factor `f_LT = 0.85` (`S_eff = 2,500 veh/h`), and 1-hour mean demand profile (`800/575 veh/h`) for `peak_surge`.

---

## 4. Confirmed Methodological Caveats Preserved
1. **Physical ESP32 Hardware:** NOT VERIFIED (no physical ESP32 connected; software RTT logic/correlation/watchdog verified via Mosquitto broker only).
2. **Internal-Junction Collision Checking:** NOT VERIFIED (`collision.check-junctions = false` by SUMO 1.27.1 default; only lane-level longitudinal collisions and teleports were monitored and confirmed `0`).
3. **Queue-Proxy Definition:** `estimated_queue_length_m` is $\sum (L_v + g_{\min,v}) = 7.5\text{ m}$ per halted incoming vehicle (`speed < 0.1 m/s`), not an inductive loop detector measurement.
4. **Heuristic Agent Design:** All 4 agents use deterministic heuristic/rule-based logic; no RL policy training, neural nets, LLMs, or generative AI inference occurred in Semester 5.
5. **No Live Weather Input:** Semester 5 contains no weather sensor ingestion or weather-adaptive yellow duration.
