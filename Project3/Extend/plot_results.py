"""Create visual summaries from results.csv and scenario_31x31.txt."""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np


HERE = Path(__file__).resolve().parent
OUT = HERE / "visualizations"
OUT.mkdir(exist_ok=True)
with (HERE / "results.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
by_name = {row["algorithm"]: row for row in rows}

COLORS = {
    "wall": "#263746",
    "floor": "#EEF3F6",
    "start": "#168C83",
    "goal": "#F4C95D",
    "hazard": "#D95D55",
}

# Scenario map
layout = (HERE / "scenario_31x31.txt").read_text(encoding="utf-8").splitlines()
lookup = {"#": 0, ".": 1, "S": 2, "G": 3, "H": 4}
grid = np.array([[lookup[cell] for cell in line] for line in layout])
fig, ax = plt.subplots(figsize=(7.2, 7.2), dpi=180)
cmap = ListedColormap([COLORS[k] for k in ("wall", "floor", "start", "goal", "hazard")])
ax.imshow(grid, cmap=cmap, vmin=0, vmax=4, interpolation="none")
ax.set_title("Gridworld stochastic 31 × 31 (seed 2026)", fontsize=15, weight="bold", pad=14)
ax.set_xlabel("Cột", labelpad=8)
ax.set_ylabel("Hàng", labelpad=8)
ax.set_xticks(np.arange(0, 31, 5)); ax.set_yticks(np.arange(0, 31, 5))
ax.set_xticks(np.arange(-.5, 31, 1), minor=True); ax.set_yticks(np.arange(-.5, 31, 1), minor=True)
ax.grid(which="minor", color="#D8E0E5", linewidth=.22, alpha=.55)
ax.tick_params(which="minor", bottom=False, left=False)
legend = [Patch(facecolor=COLORS[n], label=label) for n, label in (
    ("start", "Start"), ("goal", "Goal (+100)"), ("hazard", "Hazard (−40)"), ("wall", "Tường")
)]
ax.legend(handles=legend, loc="upper center", bbox_to_anchor=(.5, -0.11), ncol=4, frameon=False)
fig.tight_layout()
fig.savefig(OUT / "scenario_map.png", bbox_inches="tight")
plt.close(fig)

names = ["Value Iteration", "Prioritized Sweeping", "Q-Learning"]
short = ["Value Iteration", "Prioritized Sweeping", "Q-Learning"]
colors = ["#247BA0", "#F4A261", "#2A9D8F"]

# Wall-clock time and algorithm effort; Q-Learning's effort is environment
# interactions, which is intentionally labeled separately from model queries.
runtime = [float(by_name[n]["runtime_ms"]) / 1000 for n in names]
effort = [
    int(by_name["Value Iteration"]["model_transition_queries"]),
    int(by_name["Prioritized Sweeping"]["model_transition_queries"]),
    int(by_name["Q-Learning"]["training_steps"]),
]
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), dpi=180)
y = np.arange(3)
axes[0].barh(y, runtime, color=colors, height=.62)
axes[0].set_yticks(y, short); axes[0].invert_yaxis()
axes[0].set_xlabel("Giây")
axes[0].set_title("Thời gian thực thi", weight="bold")
axes[0].grid(axis="x", color="#D9E1E6", linewidth=.7); axes[0].set_axisbelow(True)
for i, value in enumerate(runtime):
    axes[0].text(value + .05, i, f"{value:.2f}s", va="center", fontsize=9)

axes[1].barh(y, effort, color=colors, height=.62)
axes[1].set_yticks(y, short); axes[1].invert_yaxis(); axes[1].set_xscale("log")
axes[1].set_xlabel("Số thao tác (thang log)")
axes[1].set_title("Truy vấn mô hình / trải nghiệm", weight="bold")
axes[1].set_xlim(right=max(effort) * 2.0)
axes[1].grid(axis="x", color="#D9E1E6", linewidth=.7); axes[1].set_axisbelow(True)
for i, value in enumerate(effort):
    axes[1].text(value * 1.07, i, f"{value:,}", va="center", fontsize=9)
fig.suptitle("Chi phí tính toán trên cùng kịch bản", fontsize=14, weight="bold")
fig.text(.5, .01, "Q-Learning: transition môi trường trong huấn luyện; VI/PS: truy vấn mô hình chuyển trạng thái.", ha="center", fontsize=8, color="#536878")
fig.tight_layout(rect=(0, .06, 1, .92))
fig.savefig(OUT / "runtime_effort.png", bbox_inches="tight")
plt.close(fig)

# Policy quality on the same fixed 300-episode evaluation set.
returns = [float(by_name[n]["avg_discounted_return"]) for n in names]
steps = [float(by_name[n]["avg_steps"]) for n in names]
success = [float(by_name[n]["success_rate_pct"]) for n in names]
fig, axes = plt.subplots(1, 3, figsize=(12, 4.0), dpi=180)
for ax, values, title, xlabel, fmt in (
    (axes[0], returns, "Reward chiết khấu", "Return trung bình", "{:.2f}"),
    (axes[1], steps, "Độ dài hành trình", "Số bước trung bình", "{:.2f}"),
    (axes[2], success, "Tỷ lệ tới đích", "Phần trăm", "{:.0f}%"),
):
    bars = ax.barh(y, values, color=colors, height=.62)
    ax.set_yticks(y, short); ax.invert_yaxis(); ax.set_title(title, weight="bold")
    ax.grid(axis="x", color="#D9E1E6", linewidth=.7); ax.set_axisbelow(True)
    ax.set_xlabel(xlabel)
    for i, (bar, value) in enumerate(zip(bars, values)):
        if title == "Reward chiết khấu":
            ax.text(value + .65, i, fmt.format(value), va="center", ha="left", color="white", fontsize=8, weight="bold")
        else:
            ax.text(value + max(values) * .025, i, fmt.format(value), va="center", fontsize=8)
    if title == "Reward chiết khấu":
        ax.set_xlim(min(values) - 2.3, 0)
    else:
        ax.set_xlim(0, max(values) * 1.25)
fig.suptitle("Chất lượng policy — 300 rollout đánh giá", fontsize=14, weight="bold")
fig.tight_layout(rect=(0, 0, 1, .9))
fig.savefig(OUT / "policy_quality.png", bbox_inches="tight")
plt.close(fig)

print(f"Visualizations saved to {OUT}")
