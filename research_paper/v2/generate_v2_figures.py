"""Generate Version 2 IEEE manuscript figures under research_paper/v2/figures/."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd

EXP_DIR = Path(r"C:\Traffic Project\experiments")
REPORTS_DIR = EXP_DIR / "reports"
AUDIT_DIR = EXP_DIR / "supplementary_audit"
RUNS_DIR = EXP_DIR / "runs"
FIG_DIR = Path(r"C:\Traffic Project\research_paper\v2\figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif"]
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.7

CTRLS = ["fixed_time", "webster_fixed", "adaptive_4agent"]
LABELS = {
    "fixed_time": "Fixed (35s/35s)",
    "webster_fixed": "Webster Constrained",
    "adaptive_4agent": "4-Agent Adaptive",
}
COLORS = {
    "fixed_time": "#5b7083",
    "webster_fixed": "#d97706",
    "adaptive_4agent": "#1f77b4",
}


def draw_box(ax, x, y, w, h, title, sub, fc, ec="#2c3e50", tfs=6.5, sfs=5.5):
    rect = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.01,rounding_size=0.025",
        facecolor=fc, edgecolor=ec, linewidth=0.95,
    )
    ax.add_patch(rect)
    ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center", fontsize=tfs, fontweight="bold", color="#111111")
    ax.text(x + w / 2, y + h * 0.27, sub, ha="center", va="center", fontsize=sfs, color="#333333")


def draw_arrow(ax, x1, y1, x2, y2, lbl=None, lx=None, ly=None):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.16,head_length=0.25", color="#2c3e50", lw=0.95),
    )
    if lbl:
        tx = (x1 + x2) / 2 if lx is None else lx
        ty = (y1 + y2) / 2 if ly is None else ly
        ax.text(tx, ty, lbl, ha="center", va="center", fontsize=5.2, color="#111111",
                bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="#cccccc", lw=0.35, alpha=0.95))


def make_fig1():
    fig, ax = plt.subplots(figsize=(3.5, 2.25), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    for y0, hh, lbl, col in [
        (0.69, 0.29, "Layer 1: Microscopic Simulation & Telemetry", "#eef5fb"),
        (0.35, 0.28, "Layer 2: 4-Agent Rule Pipeline", "#f2f8f4"),
        (0.02, 0.28, "Layer 3: Synchronized TLS, MQTT & Edge Target", "#fdf4ea"),
    ]:
        bg = patches.Rectangle((0.015, y0), 0.97, hh, facecolor=col, edgecolor="#b8c4d0", linewidth=0.7, linestyle="--")
        ax.add_patch(bg)
        ax.text(0.03, y0 + hh - 0.018, lbl, ha="left", va="top", fontsize=5.7, style="italic", color="#34495e")

    draw_box(ax, 0.04, 0.715, 0.42, 0.165, "SUMO 1.27.1 (4-Way)", "junction_4way_sem5.net.xml", "#d6e9f8")
    draw_box(ax, 0.54, 0.715, 0.42, 0.165, "TraCI Step Interface", "1.0s step, wait/speed/halt", "#d6e9f8")
    draw_arrow(ax, 0.47, 0.798, 0.53, 0.798)

    draw_box(ax, 0.055, 0.375, 0.19, 0.16, "Monitoring", "Agent 1 (Rule)", "#d4edda", tfs=6.2, sfs=5.2)
    draw_box(ax, 0.275, 0.375, 0.19, 0.16, "Analysis", "Agent 2 (Rank)", "#d4edda", tfs=6.2, sfs=5.2)
    draw_box(ax, 0.495, 0.375, 0.22, 0.16, "Optimization", "Agent 3+GLIDE", "#d4edda", tfs=6.2, sfs=5.2)
    draw_box(ax, 0.745, 0.375, 0.22, 0.16, "Supervisor", "Agent 4 Policy", "#d4edda", tfs=6.2, sfs=5.2)
    draw_arrow(ax, 0.252, 0.455, 0.268, 0.455)
    draw_arrow(ax, 0.472, 0.455, 0.488, 0.455)
    draw_arrow(ax, 0.722, 0.455, 0.738, 0.455)
    draw_arrow(ax, 0.75, 0.71, 0.16, 0.55, "state snapshot", 0.57, 0.65)

    draw_box(ax, 0.055, 0.045, 0.27, 0.16, "6-Phase TLS", "3s Yel + 2s All-Red", "#fde2c4", tfs=6.2, sfs=5.2)
    draw_box(ax, 0.365, 0.045, 0.28, 0.16, "Mosquitto MQTT", "Cmd ID + SW RTT Logic", "#fde2c4", tfs=6.1, sfs=5.1)
    draw_box(ax, 0.680, 0.045, 0.285, 0.16, "ESP32 [HW Unverified]", "12 GPIO + 15s WD FW", "#f8d7da", tfs=6.0, sfs=5.1)
    draw_arrow(ax, 0.85, 0.365, 0.51, 0.215, "approved plan", 0.72, 0.31)
    draw_arrow(ax, 0.355, 0.125, 0.335, 0.125)
    draw_arrow(ax, 0.655, 0.125, 0.672, 0.125)
    # Route setPhaseDur cleanly along far left channel outside Layer 2 box
    ax.annotate(
        "", xy=(0.048, 0.705), xytext=(0.048, 0.215),
        arrowprops=dict(arrowstyle="-|>,head_width=0.16,head_length=0.25", color="#2c3e50", lw=0.95),
    )
    ax.text(0.115, 0.65, "setPhaseDur", ha="center", va="center", fontsize=5.1, color="#111111",
            bbox=dict(boxstyle="round,pad=0.08", fc="white", ec="#cccccc", lw=0.35, alpha=0.95))

    fig.tight_layout(pad=0.15)
    fig.savefig(FIG_DIR / "fig1_system_architecture.png", dpi=300)
    plt.close(fig)


def make_fig2():
    fig, ax = plt.subplots(figsize=(3.5, 1.88), dpi=300)
    ax.set_xlim(-0.01, 1.02)
    ax.set_ylim(0, 1)
    ax.axis("off")

    draw_box(ax, 0.015, 0.56, 0.215, 0.36, "1. Monitoring", "N/S/E/W count\nspacing queue\nmean wait (s)", "#dbeafe", tfs=6.3, sfs=5.2)
    draw_box(ax, 0.265, 0.56, 0.215, 0.36, "2. Analysis", "Severity rank\nbusiest arm\nwait aggregate", "#e0f2fe", tfs=6.3, sfs=5.2)
    draw_box(ax, 0.515, 0.56, 0.22, 0.36, "3. Optimization", "Weighted score\n+0.25 boost\n[15..65s] split", "#dcfce7", tfs=6.3, sfs=5.2)
    draw_box(ax, 0.77, 0.56, 0.22, 0.36, "4. Supervisor", "10s-90s policy\napprove/reject\ndispatch flag", "#fef3c7", tfs=6.3, sfs=5.2)
    draw_arrow(ax, 0.24, 0.74, 0.258, 0.74)
    draw_arrow(ax, 0.49, 0.74, 0.508, 0.74)
    draw_arrow(ax, 0.745, 0.74, 0.763, 0.74)

    phases = [
        ("NS_GREEN\n[15..65s]+GLIDE", "#bbf7d0", 0.015, 0.21),
        ("NS_YEL\n3.0s", "#fef08a", 0.25, 0.105),
        ("ALL_RED\n2.0s", "#fecaca", 0.38, 0.11),
        ("EW_GREEN\n[15..65s]+GLIDE", "#bbf7d0", 0.515, 0.21),
        ("EW_YEL\n3.0s", "#fef08a", 0.75, 0.105),
        ("ALL_RED\n2.0s", "#fecaca", 0.88, 0.11),
    ]
    for lbl, col, x0, ww in phases:
        rect = patches.FancyBboxPatch((x0, 0.07), ww, 0.27, boxstyle="round,pad=0.008,rounding_size=0.02",
                                      facecolor=col, edgecolor="#374151", linewidth=0.8)
        ax.add_patch(rect)
        ax.text(x0 + ww / 2, 0.205, lbl, ha="center", va="center", fontsize=5.1, fontweight="bold")
    for x1, x2 in [(0.233, 0.243), (0.363, 0.373), (0.498, 0.508), (0.733, 0.743), (0.863, 0.873)]:
        draw_arrow(ax, x1, 0.205, x2, 0.205)
    draw_arrow(ax, 0.88, 0.55, 0.62, 0.355, "pending_ns/ew + clamp [15,65]s", 0.52, 0.455)

    fig.tight_layout(pad=0.15)
    fig.savefig(FIG_DIR / "fig2_four_agent_pipeline.png", dpi=300)
    plt.close(fig)


def make_fig3():
    fig, ax = plt.subplots(figsize=(3.5, 1.92), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    draw_box(ax, 0.02, 0.18, 0.30, 0.62, "Python Backend\n(HardwareMQTTClient)", "Single command_id\nCorrelation table\nRTT logic (pending HW)\nGPIO expected check", "#dbeafe", tfs=6.1, sfs=5.1)
    draw_box(ax, 0.375, 0.28, 0.245, 0.42, "Mosquitto Broker\n(:1883, SW Tested)", "Deduplicated Pub\nQoS 1 Control\nACK Timeout Verified", "#fef3c7", tfs=6.0, sfs=5.1)
    draw_box(ax, 0.675, 0.18, 0.305, 0.62, "ESP32 Firmware\n(12 GPIO Target)", "N(25,26,27) S(32,33,14)\nE(13,23,22) W(21,19,18)\n15s WD -> 3s Yel -> Red\n[Physical HW: NOT VERIFIED]", "#fee2e2", tfs=6.0, sfs=5.0)

    draw_arrow(ax, 0.325, 0.67, 0.37, 0.62)
    draw_arrow(ax, 0.625, 0.62, 0.67, 0.67)
    ax.text(0.498, 0.88, "traffic/signals/control (phase + cmd_id)", ha="center", va="center", fontsize=5.2,
            bbox=dict(boxstyle="round,pad=0.10", fc="#eef5fb", ec="#cccccc", lw=0.35))

    draw_arrow(ax, 0.67, 0.42, 0.625, 0.44)
    draw_arrow(ax, 0.37, 0.44, 0.325, 0.42)
    ax.text(0.498, 0.22, "traffic/esp32/ack (cmd_id + digitalRead)", ha="center", va="center", fontsize=5.0,
            bbox=dict(boxstyle="round,pad=0.08", fc="#fff8eb", ec="#cccccc", lw=0.35))

    draw_arrow(ax, 0.67, 0.10, 0.325, 0.10, "traffic/system/heartbeat (2s + LWT)", 0.498, 0.05)

    fig.tight_layout(pad=0.15)
    fig.savefig(FIG_DIR / "fig3_mqtt_esp32_bridge.png", dpi=300)
    plt.close(fig)


def make_fig4():
    df = pd.read_csv(REPORTS_DIR / "final_eval_comparison_summary.csv")
    scenarios = ["balanced", "unequal", "peak_surge"]
    s_labels = ["Balanced", "Unequal", "Peak Surge"]
    x = np.arange(len(scenarios))
    w = 0.25

    fig, axes = plt.subplots(1, 2, figsize=(3.5, 2.05), dpi=300)
    panels = [
        ("tripinfo_avg_waiting_time_s", "Trip Wait Time (s)", 74),
        ("tripinfo_avg_travel_time_s", "Trip Travel Time (s)", 155),
    ]
    handles, lbls = None, None
    for ax, (m, yl, ymax) in zip(axes, panels):
        for i, ctrl in enumerate(CTRLS):
            sub = df[df.controller == ctrl].set_index("scenario_id").loc[scenarios]
            vals = sub[f"{m}_mean"].values
            errs = sub[f"{m}_std"].values
            bars = ax.bar(x + (i - 1) * w, vals, w, yerr=errs, capsize=1.8, label=LABELS[ctrl], color=COLORS[ctrl], edgecolor="#222222", linewidth=0.4)
            for b, er in zip(bars, errs):
                h = b.get_height()
                ax.text(b.get_x() + b.get_width() / 2, h + er + (1.2 if ymax < 100 else 2.2), f"{h:.1f}", ha="center", va="bottom", fontsize=4.6)
        ax.set_xticks(x)
        ax.set_xticklabels(s_labels, fontsize=6.0)
        ax.set_ylabel(yl, fontsize=6.3)
        ax.tick_params(axis="y", labelsize=5.6)
        ax.grid(axis="y", linestyle=":", linewidth=0.5, alpha=0.7)
        ax.set_ylim(0, ymax)
        if handles is None:
            handles, lbls = ax.get_legend_handles_labels()

    fig.legend(handles, lbls, loc="upper center", ncol=3, fontsize=4.8, frameon=True, bbox_to_anchor=(0.5, 0.995))
    fig.tight_layout(rect=[0, 0, 1, 0.89], pad=0.35)
    fig.savefig(FIG_DIR / "fig4_tripinfo_comparison.png", dpi=300)
    plt.close(fig)


def make_fig5():
    df = pd.read_csv(AUDIT_DIR / "task2_common_window_summary.csv")
    scenarios = ["balanced", "unequal", "peak_surge"]
    s_labels = ["Balanced", "Unequal", "Peak Surge"]
    x = np.arange(len(scenarios))
    w = 0.25

    fig, axes = plt.subplots(1, 2, figsize=(3.5, 2.05), dpi=300)
    ax = axes[0]
    for i, ctrl in enumerate(CTRLS):
        sub = df[df.controller == ctrl].set_index("scenario_id").loc[scenarios]
        vals = sub["win_mean_est_agg_queue_m_mean"].values
        errs = sub["win_mean_est_agg_queue_m_std"].values
        bars = ax.bar(x + (i - 1) * w, vals, w, yerr=errs, capsize=1.8, label=LABELS[ctrl], color=COLORS[ctrl], edgecolor="#222222", linewidth=0.4)
        for b, er in zip(bars, errs):
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h + er + 5, f"{h:.0f}", ha="center", va="bottom", fontsize=4.5)
    ax.set_xticks(x)
    ax.set_xticklabels(s_labels, fontsize=5.8)
    ax.set_ylabel("Queue Proxy (m), [0,3600)s", fontsize=6.0)
    ax.tick_params(axis="y", labelsize=5.6)
    ax.set_ylim(0, 360)
    ax.grid(axis="y", linestyle=":", linewidth=0.5, alpha=0.7)
    handles, lbls = ax.get_legend_handles_labels()

    ax2 = axes[1]
    dirs = [("win_north_wait_s_mean", "N"), ("win_south_wait_s_mean", "S"), ("win_east_wait_s_mean", "E"), ("win_west_wait_s_mean", "W")]
    xd = np.arange(len(dirs))
    unq = df[df.scenario_id == "unequal"].set_index("controller")
    for i, ctrl in enumerate(CTRLS):
        vals = [unq.loc[ctrl, col] for col, _ in dirs]
        ax2.bar(xd + (i - 1) * w, vals, w, color=COLORS[ctrl], edgecolor="#222222", linewidth=0.4)
    ax2.set_xticks(xd)
    ax2.set_xticklabels([d[1] for d in dirs], fontsize=6.0)
    ax2.set_ylabel("Unequal Wait (s), [0,3600)s", fontsize=6.0)
    ax2.tick_params(axis="y", labelsize=5.6)
    ax2.set_ylim(0, 10.0)
    ax2.grid(axis="y", linestyle=":", linewidth=0.5, alpha=0.7)

    fig.legend(handles, lbls, loc="upper center", ncol=3, fontsize=4.8, frameon=True, bbox_to_anchor=(0.5, 0.995))
    fig.tight_layout(rect=[0, 0, 1, 0.89], pad=0.35)
    fig.savefig(FIG_DIR / "fig5_common_window_metrics.png", dpi=300)
    plt.close(fig)


def make_fig6():
    per_run = pd.read_csv(REPORTS_DIR / "final_eval_per_run_metrics.csv")
    fig, axes = plt.subplots(2, 1, figsize=(3.5, 2.45), dpi=300)

    ax1 = axes[0]
    box_vals, box_lbls, box_cols = [], [], []
    for sc, sc_short in [("balanced", "Bal"), ("unequal", "Unq"), ("peak_surge", "Peak")]:
        sub = per_run[(per_run.scenario_id == sc) & (per_run.controller == "adaptive_4agent")]
        box_vals.extend([sub["phase_mean_realized_green_ns_s"].values, sub["phase_mean_realized_green_ew_s"].values])
        box_lbls.extend([f"{sc_short}\nNS", f"{sc_short}\nEW"])
        box_cols.extend(["#1f77b4", "#6baed6"])
    bp = ax1.boxplot(box_vals, tick_labels=box_lbls, patch_artist=True, widths=0.55)
    for patch, col in zip(bp["boxes"], box_cols):
        patch.set_facecolor(col)
        patch.set_linewidth(0.6)
    for med in bp["medians"]:
        med.set_color("#111111")
        med.set_linewidth(0.9)
    for idx, (sc, (ns_w, ew_w)) in enumerate([("balanced", (15, 15)), ("unequal", (35, 15)), ("peak_surge", (20, 15))]):
        ax1.plot(2 * idx + 1, ns_w, "D", color="#d97706", markersize=3.5, label="Webster Constrained" if idx == 0 else "")
        ax1.plot(2 * idx + 2, ew_w, "D", color="#d97706", markersize=3.5)
    ax1.axhline(35, color="#5b7083", linestyle="--", linewidth=0.75, label="Fixed-Time (35s)")
    ax1.set_ylabel("Mean Green (s)", fontsize=6.2)
    ax1.tick_params(axis="both", labelsize=5.5)
    ax1.set_ylim(12, 42)
    ax1.grid(axis="y", linestyle=":", linewidth=0.5, alpha=0.7)
    ax1.legend(loc="upper right", fontsize=4.6, ncol=2, frameon=True)

    ax2 = axes[1]
    for ctrl in CTRLS:
        sdf = pd.read_csv(RUNS_DIR / f"final_eval__peak_surge__seed101__{ctrl}" / "traffic_eval_step.csv")
        ax2.plot(sdf["sim_time_s"], sdf["estimated_queue_length_m"].rolling(30, min_periods=1).mean(),
                 label=LABELS[ctrl], color=COLORS[ctrl], linewidth=0.9)
    ax2.axvline(3600, color="#444444", linestyle=":", linewidth=0.7)
    ax2.axvspan(900, 2100, color="#fee2e2", alpha=0.35, label="Surge (900-2100s)")
    ax2.set_xlabel("Simulation Time (s) — Peak Surge, Seed 101", fontsize=6.0)
    ax2.set_ylabel("Queue Proxy (m)", fontsize=6.2)
    ax2.tick_params(axis="both", labelsize=5.5)
    ax2.set_ylim(0, 820)
    ax2.grid(axis="y", linestyle=":", linewidth=0.5, alpha=0.7)
    ax2.legend(loc="upper left", fontsize=4.4, ncol=2, frameon=True)

    fig.tight_layout(pad=0.35)
    fig.savefig(FIG_DIR / "fig6_phase_greens_and_timeseries.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    make_fig6()
    print("Generated 6 v2 IEEE figures cleanly.")
