"""
Full Data Quality Check & Cleaning Report
WHO Life Expectancy Dataset
"""
import pandas as pd
import numpy as np
import json, warnings
warnings.filterwarnings("ignore")

BASE = r"c:\Users\shanthipandian\Desktop\IBM Project"
CSV  = BASE + r"\Life Expectancy Data.csv"

# ── LOAD RAW ──────────────────────────────────────────────────────────────────
df_raw = pd.read_csv(CSV)
df_raw.columns = df_raw.columns.str.strip()

report = {}

# ── 1. SHAPE ──────────────────────────────────────────────────────────────────
report["shape"] = {"rows": int(df_raw.shape[0]), "cols": int(df_raw.shape[1])}
report["columns"] = list(df_raw.columns)

# ── 2. COLUMN DTYPES ──────────────────────────────────────────────────────────
report["dtypes"] = {c: str(df_raw[c].dtype) for c in df_raw.columns}

# ── 3. MISSING VALUES ─────────────────────────────────────────────────────────
missing = df_raw.isnull().sum()
missing_pct = (missing / len(df_raw) * 100).round(2)
report["missing"] = {
    c: {"count": int(missing[c]), "pct": float(missing_pct[c])}
    for c in df_raw.columns if missing[c] > 0
}
report["total_missing_cells"] = int(missing.sum())

# ── 4. DUPLICATES ─────────────────────────────────────────────────────────────
dups = df_raw.duplicated()
report["duplicates"] = {
    "total": int(dups.sum()),
    "rows": df_raw[dups].index.tolist()[:5]
}

# ── 5. NEGATIVE VALUES (should not exist in health metrics) ──────────────────
num_cols = df_raw.select_dtypes(include=[np.number]).columns.tolist()
neg_issues = {}
for c in num_cols:
    neg = int((df_raw[c] < 0).sum())
    if neg > 0:
        neg_issues[c] = neg
report["negative_values"] = neg_issues

# ── 6. OUT-OF-RANGE / OUTLIERS ────────────────────────────────────────────────
bounds = {
    "Life expectancy":           (20, 100),
    "Adult Mortality":           (0, 1000),
    "Alcohol":                   (0, 25),
    "Hepatitis B":               (0, 100),
    "BMI":                       (0, 100),
    "Polio":                     (0, 100),
    "Diphtheria":                (0, 100),
    "HIV/AIDS":                  (0, 60),
    "Income composition of resources": (0, 1),
    "Schooling":                 (0, 25),
    " thinness  1-19 years":     (0, 30),
    " thinness 5-9 years":       (0, 30),
}
out_of_range = {}
for col, (lo, hi) in bounds.items():
    if col in df_raw.columns:
        mask = (df_raw[col] < lo) | (df_raw[col] > hi)
        cnt = int(mask.sum())
        if cnt > 0:
            samples = df_raw.loc[mask, ["Country","Year",col]].head(3).to_dict(orient="records")
            out_of_range[col] = {"count": cnt, "samples": samples}
report["out_of_range"] = out_of_range

# ── 7. ZERO VALUES ANALYSIS ───────────────────────────────────────────────────
# Zeros in columns where 0 is implausible
suspicious_zeros = {}
suspicious_cols = ["Life expectancy","Hepatitis B","Polio","Diphtheria","GDP","Schooling","BMI"]
for c in suspicious_cols:
    if c in df_raw.columns:
        cnt = int((df_raw[c] == 0).sum())
        if cnt > 0:
            suspicious_zeros[c] = cnt
report["suspicious_zeros"] = suspicious_zeros

# ── 8. CATEGORICAL CHECK ──────────────────────────────────────────────────────
cat_issues = {}
if "Status" in df_raw.columns:
    vals = df_raw["Status"].unique().tolist()
    nulls = int(df_raw["Status"].isnull().sum())
    cat_issues["Status"] = {"unique_values": vals, "nulls": nulls}
report["categorical"] = cat_issues

# ── 9. COUNTRY / YEAR COVERAGE ────────────────────────────────────────────────
report["coverage"] = {
    "unique_countries": int(df_raw["Country"].nunique()),
    "year_min": int(df_raw["Year"].min()),
    "year_max": int(df_raw["Year"].max()),
    "years_present": sorted(df_raw["Year"].unique().tolist()),
}

# ── 10. PERFORM CLEANING ──────────────────────────────────────────────────────
df = df_raw.copy()

cleaning_steps = []

# Step A: Strip column name whitespace
df.columns = df.columns.str.strip()
cleaning_steps.append({
    "step": "A",
    "action": "Strip whitespace from column names",
    "detail": "Some column names had leading/trailing spaces (e.g. ' thinness  1-19 years'). Stripped to clean names.",
    "before": "' thinness  1-19 years', ' thinness 5-9 years'",
    "after": "'thinness  1-19 years', 'thinness 5-9 years'",
    "rows_affected": 0
})

# Step B: Duplicates
dup_count = int(df.duplicated().sum())
df.drop_duplicates(inplace=True)
cleaning_steps.append({
    "step": "B",
    "action": "Remove duplicate rows",
    "detail": f"{dup_count} duplicate rows found and removed.",
    "before": f"{dup_count} duplicates",
    "after": "0 duplicates",
    "rows_affected": dup_count
})

# Step C: Negative values → set to NaN then fill
neg_fixed = 0
for c in df.select_dtypes(include=[np.number]).columns:
    mask = df[c] < 0
    if mask.sum() > 0:
        df.loc[mask, c] = np.nan
        neg_fixed += int(mask.sum())
cleaning_steps.append({
    "step": "C",
    "action": "Replace negative values with NaN",
    "detail": f"{neg_fixed} cells had impossible negative values in numeric health/economic columns. Set to NaN for imputation.",
    "before": f"{neg_fixed} negative values",
    "after": "Converted to NaN",
    "rows_affected": neg_fixed
})

# Step D: Fill missing numerics with column median
num_cols_clean = df.select_dtypes(include=[np.number]).columns
missing_before_fill = int(df[num_cols_clean].isnull().sum().sum())
for c in num_cols_clean:
    df[c].fillna(df[c].median(), inplace=True)
missing_after_fill = int(df[num_cols_clean].isnull().sum().sum())
cleaning_steps.append({
    "step": "D",
    "action": "Fill missing numeric values with column median",
    "detail": "Median imputation is robust to outliers. Used column median (not mean) to avoid skewing by extreme values.",
    "before": f"{missing_before_fill} missing numeric cells",
    "after": f"{missing_after_fill} missing numeric cells",
    "rows_affected": missing_before_fill
})

# Step E: Fill missing categorical with mode
cat_missing = int(df["Status"].isnull().sum())
df["Status"].fillna(df["Status"].mode()[0], inplace=True)
cleaning_steps.append({
    "step": "E",
    "action": "Fill missing categorical values with mode",
    "detail": "Missing 'Status' values filled with the most frequent category (Developing).",
    "before": f"{cat_missing} missing Status values",
    "after": "0 missing Status values",
    "rows_affected": cat_missing
})

# Step F: Out-of-range clipping for percentage columns (0–100)
pct_cols = ["Hepatitis B","Polio","Diphtheria"]
pct_fixed = 0
for c in pct_cols:
    if c in df.columns:
        mask = (df[c] < 0) | (df[c] > 100)
        pct_fixed += int(mask.sum())
        df[c] = df[c].clip(0, 100)
cleaning_steps.append({
    "step": "F",
    "action": "Clip immunisation % columns to valid range 0–100",
    "detail": f"{pct_fixed} values outside 0–100% found in Hepatitis B, Polio, Diphtheria columns and clipped.",
    "before": f"{pct_fixed} out-of-range immunisation values",
    "after": "All clipped to 0–100",
    "rows_affected": pct_fixed
})

# Step G: Income composition must be 0–1
ic_col = "Income composition of resources"
if ic_col in df.columns:
    ic_bad = int(((df[ic_col] < 0) | (df[ic_col] > 1)).sum())
    df[ic_col] = df[ic_col].clip(0, 1)
    cleaning_steps.append({
        "step": "G",
        "action": "Clip Income Composition to valid range 0–1",
        "detail": f"{ic_bad} values outside 0–1 found and clipped.",
        "before": f"{ic_bad} out-of-range values",
        "after": "All clipped to 0–1",
        "rows_affected": ic_bad
    })

# ── FINAL STATS ───────────────────────────────────────────────────────────────
report["cleaning_steps"] = cleaning_steps
report["final"] = {
    "rows": int(df.shape[0]),
    "missing_cells": int(df.isnull().sum().sum()),
    "negative_cells": int((df.select_dtypes(include=[np.number]) < 0).sum().sum()),
    "duplicates": int(df.duplicated().sum()),
}

# Summary per column after cleaning
col_summary = []
for c in df.columns:
    col_summary.append({
        "column": c,
        "dtype": str(df[c].dtype),
        "missing_raw": int(df_raw[df_raw.columns[df_raw.columns.str.strip() == c.strip()][0]].isnull().sum()) if c.strip() in [x.strip() for x in df_raw.columns] else 0,
        "missing_clean": int(df[c].isnull().sum()),
        "unique": int(df[c].nunique()),
    })
report["col_summary"] = col_summary

# Save cleaned CSV
df.to_csv(BASE + r"\Life Expectancy Data Clean.csv", index=False)

with open(BASE + r"\quality_report.json", "w") as f:
    json.dump(report, f, indent=2, default=str)

print("Done. quality_report.json written.")
print(f"Raw shape:   {df_raw.shape}")
print(f"Clean shape: {df.shape}")
print(f"Missing before: {report['total_missing_cells']}")
print(f"Missing after:  {report['final']['missing_cells']}")
print(f"Negatives fixed: {neg_fixed}")
print(f"Duplicates removed: {dup_count}")
