"""Charts for the group presentation, drawn at slide size.

Run from anywhere inside the repo:  python Drew/deck_charts.py
Writes PNGs to Drew/deck_charts/

Each chart is drawn at the size of its box on a 1920x1080 slide (WIDE = 1664x520 px,
SHORT = 1664x440 px) so the text lands at about 24 px on the slide. Backgrounds are
transparent so the charts sit on either slide color.
Colors: blue = federal student loan debt, teal = credit card debt (neighbors on the color
wheel, not opposites; checked for colorblind separation and contrast).
"""
from pathlib import Path
from textwrap import fill

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

here = Path(__file__).resolve().parent
project = here.parent / "Project"
out_dir = here / "deck_charts"
out_dir.mkdir(exist_ok=True)

BLUE, TEAL, GRAY = "#2a5db0", "#2e9e8f", "#9c9c9c"
BUREAU = TEAL
INK, INK2, GRID = "#14213D", "#4A5568", "#D9DEE6"
TOP_LABELS = ["Servicer under contract with Federal Student Aid", "MOHELA"]

DPI = 150          # 1 slide px = 1/100 in, saved at 1.5x for sharpness
WIDE = (16.64, 5.2)
SHORT = (16.64, 4.4)
LABEL = 16         # value labels, pt (about 22 px on the slide)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 18, "text.color": INK,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK,
    "xtick.labelsize": 16, "ytick.labelsize": 17, "legend.fontsize": 17,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.axisbelow": True,
})


def load(name):
    d = pd.read_csv(project / f"{name}.csv", dtype={"ZIP code": str})
    d["late"] = d["Timely response?"].eq("No")
    return d


student, card = load("federal_student_loan_debt"), load("credit_card_debt")
data = {"Federal student loan debt": (student, BLUE), "Credit card debt": (card, TEAL)}


def style(ax):
    ax.grid(axis="x", color=GRID, linewidth=1)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=0)
    ax.spines["bottom"].set_color(GRID)


def paired_barh(ax, categories, series, wrap=34):
    """Grouped horizontal bars: one row per category, one bar per series."""
    h = 0.4
    for i, (name, (vals, labels, color)) in enumerate(series.items()):
        pos = [p + (i - 0.5) * (h + 0.03) for p in range(len(categories))]
        bars = ax.barh(pos, vals, height=h, color=color, label=name)
        for b, lab in zip(bars, labels):
            ax.text(b.get_width(), b.get_y() + b.get_height() / 2, "  " + lab,
                    va="center", fontsize=LABEL, color=INK)
    ax.set_yticks(range(len(categories)), [fill(c, wrap) for c in categories])
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    style(ax)


def share_series(column, order):
    series = {}
    for name, (d, color) in data.items():
        counts = d[column].value_counts().reindex(order, fill_value=0)
        share = counts / len(d)
        series[f"{name} (n={len(d):,})"] = (share.values, [f"{s:.1%}  ({c:,})" for s, c in zip(share, counts)], color)
    return series


def save(fig, name):
    fig.savefig(out_dir / name, dpi=DPI, transparent=True)
    plt.close(fig)
    print("saved", out_dir / name)


# 1. Issues: share of each dataset's complaints
issues = card["Issue"].value_counts().index.tolist()
fig, ax = plt.subplots(figsize=WIDE, layout="constrained")
paired_barh(ax, issues, share_series("Issue", issues), wrap=40)
ax.set_xlim(0, 0.66)
ax.legend(loc="lower right", frameon=False)
save(fig, "issues_share.png")

# 2. Company response to consumer: share of each dataset
outcomes = ["Closed with explanation", "Closed with non-monetary relief", "Untimely response",
            "In progress", "Closed with monetary relief"]
fig, ax = plt.subplots(figsize=WIDE, layout="constrained")
paired_barh(ax, outcomes, share_series("Company response to consumer", outcomes), wrap=34)
ax.set_xlim(0, 0.95)
ax.legend(loc="lower right", frameon=False)
save(fig, "outcomes_share.png")

# 3. Late-response rate: all companies vs excluding the two labels
rows = ["All companies", "Without the two\ncompany labels"]
series = {}
for name, (d, color) in data.items():
    rest = d.loc[~d["Company"].isin(TOP_LABELS)]
    series[name] = (
        [d["late"].mean(), rest["late"].mean()],
        [f"{d['late'].mean():.1%}  ({d['late'].sum():,} of {len(d):,})",
         f"{rest['late'].mean():.1%}  ({rest['late'].sum():,} of {len(rest):,})"],
        color,
    )
fig, ax = plt.subplots(figsize=SHORT, layout="constrained")
paired_barh(ax, rows, series)
ax.set_yticks(range(len(rows)), rows)
ax.set_xlim(0, 0.34)
ax.set_xlabel("Share marked late (Timely response? = No)")
ax.legend(loc="lower right", frameon=False)
save(fig, "late_gap.png")

# 4. Late responses by company label, student loans
s = student.groupby("Company")["late"].agg(late="sum", n="count").sort_values("late", ascending=False)
other = s.iloc[2:].sum()
parts = pd.DataFrame({"late": [s.iloc[0]["late"], s.iloc[1]["late"], other["late"]],
                      "n": [s.iloc[0]["n"], s.iloc[1]["n"], other["n"]]},
                     index=["Servicer under contract\nwith Federal Student Aid", "MOHELA",
                            f"All other {len(s) - 2} companies"])
fig, ax = plt.subplots(figsize=SHORT, layout="constrained")
bars = ax.barh(range(3), parts["late"], color=[BLUE, BLUE, GRAY], height=0.62)
for b, (_, r) in zip(bars, parts.iterrows()):
    ax.text(b.get_width(), b.get_y() + b.get_height() / 2,
            f"  {int(r['late'])} of {int(r['n'])} complaints late ({r['late'] / r['n']:.0%})",
            va="center", fontsize=LABEL + 1, color=INK)
ax.set_yticks(range(3), parts.index)
ax.invert_yaxis()
ax.set_xlim(0, 175)
ax.set_xlabel(f"Late responses, federal student loan debt ({int(student['late'].sum())} in all)")
style(ax)
save(fig, "student_late_by_company.png")

# 5. Late-response rate by issue, one panel per debt type (scales differ ~17x)
short_issue = {
    "Attempts to collect debt not owed": "Debt not owed",
    "Written notification about debt": "Written notification",
    "False statements or representation": "False statements",
    "Took or threatened to take negative or legal action": "Negative or legal action",
    "Communication tactics": "Communication tactics",
    "Electronic communications": "Electronic communications",
    "Threatened to contact someone or share information improperly": "Contacting others",
}
fig, axes = plt.subplots(1, 2, figsize=WIDE, layout="constrained", sharey=True)
for ax, (name, (d, color)) in zip(axes, data.items()):
    g = d.groupby("Issue")["late"].agg(late="sum", n="count").reindex(issues)
    g["rate"] = g["late"] / g["n"]
    bars = ax.barh(range(len(issues)), g["rate"], color=color, height=0.66)
    for b, (_, r) in zip(bars, g.iterrows()):
        ax.text(b.get_width(), b.get_y() + b.get_height() / 2,
                f"  {r['rate']:.1%}  ({int(r['late'])} of {int(r['n']):,})", va="center", fontsize=LABEL - 1, color=INK)
    ax.set_xlim(0, g["rate"].max() * 1.9)
    ax.set_title(f"{name} (n={len(d):,})", loc="left", fontsize=18, fontweight="bold", color=INK)
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0 if g["rate"].max() > 0.1 else 1))
    ax.locator_params(axis="x", nbins=4)
    style(ax)
axes[0].set_yticks(range(len(issues)), [short_issue[i] for i in issues])
axes[0].invert_yaxis()
save(fig, "late_by_issue.png")

# 6. Credit card: which companies draw "Attempts to collect debt not owed" (after Zarek's chart)
ISSUE = "Attempts to collect debt not owed"
MIN_COMPLAINTS = 300
BUREAUS = ["EQUIFAX, INC.", "Experian Information Solutions Inc.", "TRANSUNION INTERMEDIATE HOLDINGS, INC."]
NAMES = {"EQUIFAX, INC.": "Equifax", "Experian Information Solutions Inc.": "Experian",
         "TRANSUNION INTERMEDIATE HOLDINGS, INC.": "TransUnion",
         "Resurgent Capital Services L.P.": "Resurgent Capital", "ENCORE CAPITAL GROUP INC.": "Encore Capital",
         "Portfolio Recovery Associates, LLC": "Portfolio Recovery", "CAPITAL ONE FINANCIAL CORPORATION": "Capital One",
         "CL Holdings LLC": "CL Holdings", "CITIBANK, N.A.": "Citibank", "SYNCHRONY FINANCIAL": "Synchrony",
         "Spring Oaks Capital, LLC": "Spring Oaks Capital", "AMERICAN EXPRESS COMPANY": "American Express",
         "NAVY FEDERAL CREDIT UNION": "Navy Federal", "BANK OF AMERICA, NATIONAL ASSOCIATION": "Bank of America"}
g = card.groupby("Company").agg(total=("Issue", "size"), n_issue=("Issue", lambda x: (x == ISSUE).sum()))
g["rate"] = g["n_issue"] / g["total"]
overall = (card["Issue"] == ISSUE).mean()
top_count = g.sort_values("n_issue", ascending=False).head(8)
top_rate = g[g["total"] >= MIN_COMPLAINTS].sort_values("rate", ascending=False).head(8)
missing = [c for c in list(top_count.index) + list(top_rate.index) if c not in NAMES]
assert not missing, f"Add short names for: {missing}"
fig, axes = plt.subplots(1, 2, figsize=WIDE, layout="constrained")
for ax, frame, col, title in [
    (axes[0], top_count, "n_issue", "Most complaints about it (count)"),
    (axes[1], top_rate, "rate", f"Share of own complaints ({MIN_COMPLAINTS}+ total)"),
]:
    colors = [BUREAU if c in BUREAUS else GRAY for c in frame.index]
    bars = ax.barh(range(len(frame)), frame[col], color=colors, height=0.66)
    for b, (_, r) in zip(bars, frame.iterrows()):
        txt = f"  {int(r['n_issue']):,}" if col == "n_issue" else f"  {r['rate']:.0%}  (n={int(r['total']):,})"
        ax.text(b.get_width(), b.get_y() + b.get_height() / 2, txt, va="center", fontsize=LABEL - 1, color=INK)
    ax.set_yticks(range(len(frame)), [NAMES[c] for c in frame.index])
    ax.invert_yaxis()
    ax.set_title(title, loc="left", fontsize=18, fontweight="bold", color=INK)
    style(ax)
axes[0].set_xlim(0, top_count["n_issue"].max() * 1.3)
axes[0].xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
axes[0].locator_params(axis="x", nbins=4)
axes[1].set_xlim(0, 1.25)
axes[1].xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
axes[1].set_xticks([0, 0.25, 0.5, 0.75, 1])
axes[1].axvline(overall, color=INK2, linestyle="--", linewidth=1.5)
axes[1].set_ylim(len(top_rate) - 0.5, -1.3)
axes[1].text(overall, -0.85, f" all companies {overall:.1%}", fontsize=LABEL - 1, color=INK2, va="center")
save(fig, "company_comparison.png")

# 7. Forwarding delay: late rate by time from "Date received" to "Date sent to company"
bins = [-1, 1 / 24, 1, 7, 30, 10**6]
buckets = ["Under 1 hour", "1 hour – 1 day", "1 – 7 days", "7 – 30 days", "Over 30 days"]
fig, axes = plt.subplots(1, 2, figsize=WIDE, layout="constrained", sharey=True)
for ax, (name, (d, color)) in zip(axes, data.items()):
    d = d.copy()
    gap = (pd.to_datetime(d["Date sent to company"]) - pd.to_datetime(d["Date received"])).dt.total_seconds() / 86400
    d["bucket"] = pd.cut(gap, bins, labels=buckets)
    frames = {"All companies": (d, color),
              "Without the two labels": (d.loc[~d["Company"].isin(TOP_LABELS)], GRAY)}
    xmax = 0
    for i, (label, (f, c)) in enumerate(frames.items()):
        g = f.groupby("bucket", observed=False)["late"].agg(late="sum", n="count")
        g["rate"] = g["late"] / g["n"]
        xmax = max(xmax, g["rate"].max())
        pos = [p + (i - 0.5) * 0.42 for p in range(len(buckets))]
        bars = ax.barh(pos, g["rate"], height=0.38, color=c, label=label)
        for b, (_, r) in zip(bars, g.iterrows()):
            ax.text(b.get_width(), b.get_y() + b.get_height() / 2,
                    f"  {r['rate']:.1%}  ({int(r['late'])} of {int(r['n']):,})", va="center", fontsize=LABEL - 3, color=INK)
    ax.set_xlim(0, xmax * 2.0)
    ax.set_title(f"{name} (n={len(d):,})", loc="left", fontsize=18, fontweight="bold", color=INK)
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0 if xmax > 0.1 else 1))
    ax.locator_params(axis="x", nbins=4)
    ax.legend(loc="upper right", frameon=False, fontsize=15)
    style(ax)
axes[0].set_yticks(range(len(buckets)), buckets)
axes[0].invert_yaxis()
save(fig, "forwarding_delay.png")
