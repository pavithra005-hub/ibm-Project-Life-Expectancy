"""
Export histogram bins + box plot stats for all numeric columns.
"""
import pandas as pd, numpy as np, json, warnings
warnings.filterwarnings("ignore")

BASE = r"c:\Users\shanthipandian\Desktop\IBM Project"
df = pd.read_csv(BASE + r"\Life Expectancy Data.csv")
df.columns = df.columns.str.strip()
df.rename(columns={"Life expectancy": "Life_Expectancy"}, inplace=True)

num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
for c in num_cols:
    df[c].fillna(df[c].median(), inplace=True)

# friendly display names
LABELS = {
    "Life_Expectancy":                "Life Expectancy",
    "Adult Mortality":                "Adult Mortality",
    "infant deaths":                  "Infant Deaths",
    "Alcohol":                        "Alcohol",
    "percentage expenditure":         "Health Expenditure %",
    "Hepatitis B":                    "Hepatitis B",
    "Measles":                        "Measles",
    "BMI":                            "BMI",
    "under-five deaths":              "Under-5 Deaths",
    "Polio":                          "Polio",
    "Total expenditure":              "Total Expenditure",
    "Diphtheria":                     "Diphtheria",
    "HIV/AIDS":                       "HIV/AIDS",
    "GDP":                            "GDP",
    "Population":                     "Population",
    "thinness  1-19 years":           "Thinness 1-19 yrs",
    "thinness 5-9 years":             "Thinness 5-9 yrs",
    "Income composition of resources":"Income Composition",
    "Schooling":                      "Schooling",
    "Year":                           "Year",
}

# detect skew shape label
def shape_label(s, k):
    if abs(s) < 0.5:   return "Normal / Symmetric"
    elif s > 1.5:      return "Heavy Right Skew"
    elif s > 0.5:      return "Moderate Right Skew"
    elif s < -1.5:     return "Heavy Left Skew"
    else:              return "Moderate Left Skew"

results = []
skip = ["Year"]

for col in num_cols:
    if col in skip:
        continue
    series = df[col].dropna()
    # histogram: 20 bins
    counts, edges = np.histogram(series, bins=20)
    bin_labels = [f"{edges[i]:.1f}–{edges[i+1]:.1f}" for i in range(len(counts))]
    # box plot stats
    q1  = float(np.percentile(series, 25))
    med = float(np.median(series))
    q3  = float(np.percentile(series, 75))
    iqr = q3 - q1
    lo  = float(max(series.min(), q1 - 1.5 * iqr))
    hi  = float(min(series.max(), q3 + 1.5 * iqr))
    outliers_low  = series[series < lo].values.tolist()[:10]
    outliers_high = series[series > hi].values.tolist()[:10]
    skew = float(series.skew())
    kurt = float(series.kurtosis())
    results.append({
        "col":   col,
        "label": LABELS.get(col, col),
        "hist":  {"bins": bin_labels, "counts": [int(c) for c in counts]},
        "box":   {
            "min": round(float(series.min()), 2),
            "q1":  round(q1, 2),
            "med": round(med, 2),
            "q3":  round(q3, 2),
            "max": round(float(series.max()), 2),
            "lo_fence": round(lo, 2),
            "hi_fence": round(hi, 2),
            "outlier_count_low":  len([x for x in series if x < lo]),
            "outlier_count_high": len([x for x in series if x > hi]),
        },
        "stats": {
            "mean":   round(float(series.mean()), 3),
            "median": round(med, 3),
            "std":    round(float(series.std()), 3),
            "skew":   round(skew, 3),
            "kurt":   round(kurt, 3),
            "min":    round(float(series.min()), 3),
            "max":    round(float(series.max()), 3),
        },
        "shape": shape_label(skew, kurt),
    })

with open(BASE + r"\distribution_data.json", "w") as f:
    json.dump(results, f)

print(f"Done. {len(results)} columns exported.")
for r in results:
    print(f"  {r['label']:30s}  skew={r['stats']['skew']:7.3f}  shape={r['shape']}")
