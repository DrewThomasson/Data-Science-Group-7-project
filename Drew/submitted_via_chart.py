"""Submitted-via chart: complaint channel mix and late-response rate, student loan vs credit card.

Run from anywhere inside the repo:  python Drew/submitted_via_chart.py
Writes Drew/Submitted_Via_Late_Responses.png
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter

here = Path(__file__).resolve().parent
project = here.parent / "Project"

datasets = {
    "Federal student loan debt": project / "federal_student_loan_debt.csv",
    "Credit card debt": project / "credit_card_debt.csv",
}
colors = {"Federal student loan debt": "#257de0", "Credit card debt": "#f47230"}
channels = ["Web", "Phone", "Postal mail", "Referral"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

rows = []
for label, path in datasets.items():
    d = pd.read_csv(path, dtype={"ZIP code": str})
    d["late"] = d["Timely response?"].eq("No")
    g = d.groupby("Submitted via")["late"].agg(late="sum", n="count").reindex(channels, fill_value=0)
    g["share"] = g["n"] / len(d)
    g["late_rate"] = g["late"] / g["n"]
    g["dataset"] = label
    g["total"] = len(d)
    rows.append(g.reset_index())
summary = pd.concat(rows, ignore_index=True)

plt.rcParams.update({
    "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "axes.spines.left": False, "axes.axisbelow": True,
})
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), layout="constrained")
bar_h = 0.36
y = range(len(channels))

for ax, metric, title in [
    (axes[0], "share", "Share of each dataset's complaints"),
    (axes[1], "late_rate", "Share marked late (Timely response? = No)"),
]:
    for i, (label, color) in enumerate(colors.items()):
        s = summary[summary["dataset"].eq(label)].set_index("Submitted via").loc[channels]
        pos = [p + (i - 0.5) * (bar_h + 0.04) for p in y]
        bars = ax.barh(pos, s[metric], height=bar_h, color=color, label=label)
        for b, (_, r) in zip(bars, s.iterrows()):
            if metric == "share":
                txt = f"{r['share']:.1%}  (n={r['n']:,})"
            else:
                txt = f"{r['late_rate']:.1%}  ({int(r['late'])} of {r['n']:,})"
            ax.text(b.get_width(), b.get_y() + b.get_height() / 2,
                    "  " + txt, va="center", fontsize=8.5, color=INK)
    ax.set_yticks(list(y), channels)
    ax.invert_yaxis()
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.tick_params(axis="y", length=0)
    ax.spines["bottom"].set_color(GRID)

axes[0].set_xlim(0, 1.32)
axes[1].set_xlim(0, 0.5)
axes[0].set_xticks([0, 0.25, 0.5, 0.75, 1])
axes[1].legend(loc="lower right", frameon=False)
fig.suptitle("How complaints were submitted, and how often the response was late",
             x=0.01, ha="left", fontsize=13, fontweight="bold")
fig.text(0.01, -0.03,
         "Source: CFPB complaint exports in Project/ (all rows; student loan n=730, credit card n=35,912). "
         "Phone, mail and referral groups are small — one complaint moves the student-loan phone rate by ~14 points.",
         fontsize=8, color=INK2, ha="left")

out = here / "Submitted_Via_Late_Responses.png"
fig.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
print(summary.to_string(index=False))
print("saved", out)
