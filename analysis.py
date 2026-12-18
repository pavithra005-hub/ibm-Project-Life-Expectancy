"""
Life Expectancy Data Analysis
Full pipeline: load → clean → statistics → charts → export JSON for HTML report
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os, json, warnings
warnings.filterwarnings("ignore")

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE   = r"c:\Users\shanthipandian\Desktop\IBM Project"
CSV    = os.path.join(BASE, "Life Expectancy Data.csv")
OUT    = os.path.join(BASE, "charts")
os.makedirs(OUT, exist_ok=True)

STYLE = {
    "fig_bg":    "#ffffff",
    "axes_bg":   "#f7f8fa",
    "grid":      "#e5e7eb",
    "accent":    "#3b82d4",
    "secondary": "#7c5cd8",
    "bar1":      "#3b82d4",
    "bar2":      "#7c5cd8",
    "text":      "#1f2328",
    "muted":     "#57606a",
}

plt.rcParams.update({
    "figure.facecolor":  STYLE["fig_bg"],
    "axes.facecolor":    STYLE["axes_bg"],
    "axes.edgecolor":    STYLE["grid"],
    "axes.labelcolor":   STYLE["text"],
    "xtick.color":       STYLE["muted"],
    "ytick.color":       STYLE["muted"],
    "text.color":        STYLE["text"],
    "grid.color":        STYLE["grid"],
    "grid.linewidth":    0.8,
    "font.family":       "sans-serif",
    "axes.spines.top":   False,
    "axes.spines.right": False,
})

# ── 1. LOAD ────────────────────────────────────────────────────────────────────
df_raw = pd.read_csv(CSV)
df_raw.columns = df_raw.columns.str.strip()
df_raw.rename(columns={"Life expectancy": "Life_Expectancy"}, inplace=True)

load_info = {
    "rows": int(df_raw.shape[0]),
    "cols": int(df_raw.shape[1]),
    "columns": list(df_raw.columns),
}

# ── 2. CLEAN ───────────────────────────────────────────────────────────────────
missing_before = int(df_raw.isnull().sum().sum())
df = df_raw.copy()

num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
for c in num_cols:
    df[c].fillna(df[c].median(), inplace=True)

cat_cols = df.select_dtypes(include=["object"]).columns.tolist()
for c in cat_cols:
    df[c].fillna(df[c].mode()[0], inplace=True)

missing_after = int(df.isnull().sum().sum())
duplicates    = int(df_raw.duplicated().sum())
df.drop_duplicates(inplace=True)

clean_info = {
    "missing_before": missing_before,
    "missing_after":  missing_after,
    "duplicates_removed": duplicates,
    "rows_after_clean": int(df.shape[0]),
}

# ── 3. STATISTICS ─────────────────────────────────────────────────────────────
desc = df[num_cols].describe().round(2)
stats_records = desc.reset_index().rename(columns={"index": "stat"}).to_dict(orient="records")

developing = df[df["Status"] == "Developing"]["Life_Expectancy"].mean()
developed  = df[df["Status"] == "Developed"]["Life_Expectancy"].mean()

top5_life = (
    df.groupby("Country")["Life_Expectancy"]
    .mean().round(2).nlargest(5).reset_index()
    .rename(columns={"Life_Expectancy": "Avg_Life_Expectancy"})
    .to_dict(orient="records")
)
bot5_life = (
    df.groupby("Country")["Life_Expectancy"]
    .mean().round(2).nsmallest(5).reset_index()
    .rename(columns={"Life_Expectancy": "Avg_Life_Expectancy"})
    .to_dict(orient="records")
)

corr_target = (
    df[num_cols].corr()["Life_Expectancy"]
    .drop("Life_Expectancy").round(3).sort_values(ascending=False)
)

key_stats = {
    "avg_life_expectancy": round(df["Life_Expectancy"].mean(), 2),
    "min_life_expectancy": round(df["Life_Expectancy"].min(), 2),
    "max_life_expectancy": round(df["Life_Expectancy"].max(), 2),
    "std_life_expectancy": round(df["Life_Expectancy"].std(), 2),
    "avg_developing":      round(developing, 2),
    "avg_developed":       round(developed, 2),
    "countries":           int(df["Country"].nunique()),
    "years":               f"{int(df['Year'].min())} – {int(df['Year'].max())}",
}

# ── 4. CHARTS ─────────────────────────────────────────────────────────────────
charts = {}

# Chart 1 – Global avg life expectancy by year
fig, ax = plt.subplots(figsize=(9, 4))
yr = df.groupby("Year")["Life_Expectancy"].mean().reset_index()
ax.plot(yr["Year"], yr["Life_Expectancy"], color=STYLE["accent"], lw=2.5, marker="o", markersize=5)
ax.fill_between(yr["Year"], yr["Life_Expectancy"], alpha=0.12, color=STYLE["accent"])
ax.set_title("Global Average Life Expectancy Over Time", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Year"); ax.set_ylabel("Life Expectancy (years)")
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1f"))
ax.grid(True, axis="y"); ax.grid(False, axis="x")
p = os.path.join(OUT, "chart1_trend.png"); fig.savefig(p, dpi=130, bbox_inches="tight"); plt.close()
charts["chart1"] = "charts/chart1_trend.png"

# Chart 2 – Developed vs Developing
fig, ax = plt.subplots(figsize=(6, 4))
grp = df.groupby(["Year","Status"])["Life_Expectancy"].mean().reset_index()
for status, color in [("Developed", STYLE["accent"]), ("Developing", STYLE["secondary"])]:
    sub = grp[grp["Status"] == status]
    ax.plot(sub["Year"], sub["Life_Expectancy"], label=status, color=color, lw=2.2, marker="o", markersize=4)
ax.set_title("Life Expectancy: Developed vs Developing", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Year"); ax.set_ylabel("Avg Life Expectancy")
ax.legend(frameon=False); ax.grid(True, axis="y"); ax.grid(False, axis="x")
p = os.path.join(OUT, "chart2_status.png"); fig.savefig(p, dpi=130, bbox_inches="tight"); plt.close()
charts["chart2"] = "charts/chart2_status.png"

# Chart 3 – Top 10 & Bottom 10 countries
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
country_avg = df.groupby("Country")["Life_Expectancy"].mean().round(2)
top10 = country_avg.nlargest(10).sort_values()
bot10 = country_avg.nsmallest(10).sort_values(ascending=False)
axes[0].barh(top10.index, top10.values, color=STYLE["bar1"])
axes[0].set_title("Top 10 Countries", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Avg Life Expectancy")
axes[1].barh(bot10.index, bot10.values, color=STYLE["bar2"])
axes[1].set_title("Bottom 10 Countries", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Avg Life Expectancy")
fig.suptitle("Countries by Average Life Expectancy", fontsize=13, fontweight="bold", y=1.01)
fig.tight_layout()
p = os.path.join(OUT, "chart3_countries.png"); fig.savefig(p, dpi=130, bbox_inches="tight"); plt.close()
charts["chart3"] = "charts/chart3_countries.png"

# Chart 4 – Correlation bar chart
fig, ax = plt.subplots(figsize=(9, 5))
colors = [STYLE["accent"] if v >= 0 else STYLE["secondary"] for v in corr_target.values]
ax.barh(corr_target.index, corr_target.values, color=colors)
ax.axvline(0, color=STYLE["text"], lw=0.8)
ax.set_title("Correlation of Features with Life Expectancy", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Pearson Correlation")
ax.grid(True, axis="x"); ax.grid(False, axis="y")
fig.tight_layout()
p = os.path.join(OUT, "chart4_correlation.png"); fig.savefig(p, dpi=130, bbox_inches="tight"); plt.close()
charts["chart4"] = "charts/chart4_correlation.png"

# Chart 5 – Scatter: Schooling vs Life Expectancy
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.scatter(df["Schooling"], df["Life_Expectancy"], alpha=0.25, s=15, color=STYLE["accent"])
m, b = np.polyfit(df["Schooling"].dropna(), df.loc[df["Schooling"].notna(), "Life_Expectancy"], 1)
x_line = np.linspace(df["Schooling"].min(), df["Schooling"].max(), 200)
ax.plot(x_line, m * x_line + b, color=STYLE["secondary"], lw=2, label=f"Trend (r={corr_target['Schooling']:.2f})")
ax.set_title("Schooling vs Life Expectancy", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Schooling (years)"); ax.set_ylabel("Life Expectancy")
ax.legend(frameon=False); ax.grid(True)
p = os.path.join(OUT, "chart5_schooling.png"); fig.savefig(p, dpi=130, bbox_inches="tight"); plt.close()
charts["chart5"] = "charts/chart5_schooling.png"

# Chart 6 – Distribution histogram
fig, ax = plt.subplots(figsize=(7, 4))
ax.hist(df["Life_Expectancy"], bins=30, color=STYLE["accent"], edgecolor="white", linewidth=0.5)
ax.axvline(df["Life_Expectancy"].mean(), color=STYLE["secondary"], lw=2, linestyle="--", label=f"Mean = {df['Life_Expectancy'].mean():.1f}")
ax.set_title("Distribution of Life Expectancy", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Life Expectancy (years)"); ax.set_ylabel("Frequency")
ax.legend(frameon=False); ax.grid(True, axis="y"); ax.grid(False, axis="x")
p = os.path.join(OUT, "chart6_distribution.png"); fig.savefig(p, dpi=130, bbox_inches="tight"); plt.close()
charts["chart6"] = "charts/chart6_distribution.png"

# ── 5. EXPORT JSON for HTML ────────────────────────────────────────────────────
payload = {
    "load_info":    load_info,
    "clean_info":   clean_info,
    "key_stats":    key_stats,
    "stats_table":  stats_records,
    "top5":         top5_life,
    "bottom5":      bot5_life,
    "corr_top5":    corr_target.head(5).reset_index().rename(columns={"index":"feature","Life_Expectancy":"corr"}).to_dict(orient="records"),
    "charts":       charts,
}

with open(os.path.join(BASE, "analysis_results.json"), "w") as f:
    json.dump(payload, f, indent=2)

print("Analysis complete.")
print(f"   Charts saved to: {OUT}")
print(f"   Results JSON: analysis_results.json")
