"""Export granular data needed for interactive Chart.js charts."""
import pandas as pd, numpy as np, json, os, warnings
warnings.filterwarnings("ignore")

BASE = r"c:\Users\shanthipandian\Desktop\IBM Project"
CSV  = os.path.join(BASE, "Life Expectancy Data.csv")

df = pd.read_csv(CSV)
df.columns = df.columns.str.strip()
df.rename(columns={"Life expectancy": "Life_Expectancy"}, inplace=True)
num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
for c in num_cols:
    df[c].fillna(df[c].median(), inplace=True)
df["Status"].fillna(df["Status"].mode()[0], inplace=True)

# 1. Trend by year (all + by status)
yr_all = df.groupby("Year")["Life_Expectancy"].mean().round(2)
yr_dev  = df[df["Status"]=="Developed"].groupby("Year")["Life_Expectancy"].mean().round(2)
yr_devg = df[df["Status"]=="Developing"].groupby("Year")["Life_Expectancy"].mean().round(2)
years = sorted(yr_all.index.tolist())

trend = {
    "years":      [int(y) for y in years],
    "all":        [float(yr_all.get(y, 0)) for y in years],
    "developed":  [float(yr_dev.get(y,  0)) for y in years],
    "developing": [float(yr_devg.get(y, 0)) for y in years],
}

# 2. Top 10 / Bottom 10 countries
country_avg = df.groupby("Country")["Life_Expectancy"].mean().round(2)
top10  = country_avg.nlargest(10).reset_index().rename(columns={"Life_Expectancy":"avg"})
bot10  = country_avg.nsmallest(10).reset_index().rename(columns={"Life_Expectancy":"avg"})

# 3. Correlation with Life Expectancy
corr = df[num_cols].corr()["Life_Expectancy"].drop("Life_Expectancy").round(3).sort_values(ascending=False)
corr_data = [{"feature": k, "corr": float(v)} for k, v in corr.items()]

# 4. Distribution buckets
hist_vals, hist_edges = np.histogram(df["Life_Expectancy"].dropna(), bins=20)
distribution = {
    "labels": [f"{hist_edges[i]:.1f}-{hist_edges[i+1]:.1f}" for i in range(len(hist_vals))],
    "values": [int(v) for v in hist_vals],
}

# 5. Schooling scatter (sample 500 for performance)
scatter_df = df[["Schooling","Life_Expectancy","Status"]].dropna().sample(min(600, len(df)), random_state=42)
scatter = [{"x": round(float(r.Schooling),1), "y": round(float(r.Life_Expectancy),1), "s": r.Status}
           for _, r in scatter_df.iterrows()]

# 6. Full stats table (all countries, latest year per country)
latest = df.sort_values("Year").groupby("Country").last().reset_index()
stats_table = latest[["Country","Year","Status","Life_Expectancy","Adult Mortality",
                       "Schooling","GDP","HIV/AIDS","Polio","Diphtheria"]].copy()
stats_table.columns = ["Country","Year","Status","Life Expectancy","Adult Mortality",
                       "Schooling","GDP","HIV/AIDS","Polio","Diphtheria"]
stats_table = stats_table.round(2)
stats_records = stats_table.to_dict(orient="records")

# 7. Radar chart: avg of key indicators by status (normalised 0-100)
def norm(series):
    mn, mx = series.min(), series.max()
    return round(float((series.mean() - mn) / (mx - mn) * 100), 1) if mx != mn else 50.0

radar_features = ["Schooling","GDP","Polio","Diphtheria","BMI","Income composition of resources"]
radar_labels   = ["Schooling","GDP","Polio","Diphtheria","BMI","Income Index"]
radar = {"labels": radar_labels}
for status in ["Developed","Developing"]:
    sub = df[df["Status"]==status]
    radar[status] = [norm(df[f]) if f not in sub.columns else
                     round(float((sub[f].mean()-df[f].min())/(df[f].max()-df[f].min())*100),1)
                     for f in radar_features]

payload = {
    "trend":       trend,
    "top10":       top10.to_dict(orient="records"),
    "bot10":       bot10.to_dict(orient="records"),
    "corr":        corr_data,
    "distribution":distribution,
    "scatter":     scatter,
    "stats_table": stats_records,
    "radar":       radar,
}

with open(os.path.join(BASE, "chart_data.json"), "w") as f:
    json.dump(payload, f)

print("Done. chart_data.json written.")
