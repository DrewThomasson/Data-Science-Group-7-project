"""Date-gap chart: does the time between "Date received" and "Date sent to company"
relate to late responses (Timely response? = No)?

Run from anywhere inside the repo:  python Drew/date_gap_chart.py
Writes Drew/Date_Gap_Late_Responses.png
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
top_labels = ["Servicer under contract with Federal Student Aid", "MOHELA"]
bins = [-1, 1 / 24, 1, 7, 30, 10**6]
buckets = ["Under 1 hour", "1 hour – 1 day", "1 – 7 days", "7 – 30 days", "Over 30 days"]
series = {
    "All companies": "#257de0",
    "Excluding FSA servicer label and MOHELA": "#9c9c9c",
}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"


def late_by_gap(frame):
    g = frame.groupby("gap_bucket", observed=False)["late"].agg(late="sum", n="count")
    g["rate"] = g["late"] / g["n"]
    return g


plt.rcParams.update({
    "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "axes.spines.left": False, "axes.axisbelow": True,
})
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), layout="constrained")
bar_h = 0.36

for ax, (label, path) in zip(axes, datasets.items()):
    d = pd.read_csv(path, dtype={"ZIP code": str})
    received = pd.to_datetime(d["Date received"])
    sent = pd.to_datetime(d["Date sent to company"])
    d["gap_days"] = (sent - received).dt.total_seconds() / 86400
    d["gap_bucket"] = pd.cut(d["gap_days"], bins, labels=buckets)
    d["late"] = d["Timely response?"].eq("No")

    frames = {
        "All companies": d,
        "Excluding FSA servicer label and MOHELA": d.loc[~d["Company"].isin(top_labels)],
    }
    xmax = 0
    for i, (name, color) in enumerate(series.items()):
        g = late_by_gap(frames[name])
        xmax = max(xmax, g["rate"].max())
        pos = [p + (i - 0.5) * (bar_h + 0.04) for p in range(len(buckets))]
        bars = ax.barh(pos, g["rate"], height=bar_h, color=color, label=name)
        for b, (_, r) in zip(bars, g.iterrows()):
            ax.text(b.get_width(), b.get_y() + b.get_height() / 2,
                    f"  {r['rate']:.1%}  ({int(r['late'])} of {int(r['n']):,})",
                    va="center", fontsize=8.5, color=INK)

    ax.set_yticks(range(len(buckets)), buckets)
    ax.invert_yaxis()
    ax.set_xlim(0, xmax * 1.45)
    ax.set_title(f"{label}  (n={len(d):,})", loc="left", fontsize=11, fontweight="bold")
    ax.set_xlabel("Share marked late (Timely response? = No)")
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0 if xmax > 0.1 else 1))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.tick_params(axis="y", length=0)
    ax.spines["bottom"].set_color(GRID)

axes[0].set_ylabel("Time from Date received to Date sent to company", color=INK2)
fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper right", ncol=2, frameon=False)
fig.suptitle("Late responses by time from received to sent to company",
             x=0.01, ha="left", fontsize=13, fontweight="bold")
fig.text(0.01, -0.06,
         "Source: CFPB complaint exports in Project/ (all rows). The two panels use different scales: "
         "student-loan rates are far higher overall.\n"
         "Most complaints are sent within an hour (79% student loan, 89% credit card). "
         "Small groups, such as 23 student-loan complaints at 1 hour – 1 day, swing easily.",
         fontsize=8, color=INK2, ha="left")

out = here / "Date_Gap_Late_Responses.png"
fig.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
print("saved", out)
