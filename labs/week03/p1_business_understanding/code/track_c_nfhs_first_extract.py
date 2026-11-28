# Week 3 · Studio P1 · Track C (district development): first extract and data dictionary from NFHS-5.
# Input : ../data/nfhs5_districts_long.csv, a copy of d:\LEctures\Book\data\nfhs5_districts_long.csv
#         (NFHS-5 district fact sheets, Phase 1 only, 341 districts in 21 states/UTs; compiled by
#         Pratap Vardhan; CC BY 4.0; see ../data/nfhs5_SOURCE.md)
# Output: ../outputs/trackC_*  (first extract, data dictionary, quality checks, two charts)
# Run   : python track_c_nfhs_first_extract.py

# %% Step 1: Load the long file and look at its shape
import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
NFHS_FILE = os.path.join(HERE, "..", "data", "nfhs5_districts_long.csv")   # copy of the book's file; change if yours is elsewhere
pd.set_option("display.width", 140)

long = pd.read_csv(NFHS_FILE)
print("Rows, columns:", long.shape)
print(long.columns.tolist())
print("States/UTs:", long["State"].nunique(), "| districts (state + name):", long.groupby(["State", "District"]).ngroups,
      "| unique district names:", long["District"].nunique(), "| indicators:", long["Indicator"].nunique())
print(long.head(3).to_string())

# %% Step 2: Quality checks on the long file
per_district = long.groupby(["State", "District"]).size()
print("Rows per district:", per_district.value_counts().to_dict())
dup_names = long.groupby("District")["State"].nunique()
print("District names used in two states:", dup_names[dup_names > 1].index.tolist())
print()
print("NFHS-5 notes:")
print(long["NFHS-5-note"].value_counts(dropna=False).to_string())
hidden = long["NFHS-5-note"].str.startswith("Percentage not shown", na=False)
print("Rows with 'not shown' that still carry a number:", int(long.loc[hidden, "NFHS-5"].notna().sum()))
print("Missing NFHS-5 values:", int(long["NFHS-5"].isna().sum()), "| missing NFHS-4 values:", int(long["NFHS-4"].isna().sum()))
names = pd.Series(long["Indicator"].unique())
wording = names.str.replace(r"^\d+\.\s*", "", regex=True)
twice = names[wording.duplicated(keep=False)]
print("Indicators whose wording appears under two numbers:", len(twice), "(blood sugar and blood pressure: women first, then men)")
print(twice.str[:60].tolist())

# %% Step 3: Put the long file in SQLite and pull a wide extract with SQL
CHOSEN = {  # short name: indicator number in the fact sheet
    "stunted_pct": 73, "wasted_pct": 74, "underweight_pct": 76, "child_anaemia_pct": 81,
    "women_10yr_school_pct": 15, "women_literate_pct": 14, "child_marriage_pct": 16,
    "electricity_pct": 7, "improved_sanitation_pct": 9, "clean_fuel_pct": 10, "health_insurance_pct": 12,
    "institutional_births_pct": 42, "full_vaccination_pct": 49, "oop_delivery_rs": 39,
}
con = sqlite3.connect(":memory:")
db = long.rename(columns={"State": "state", "State-Code": "state_code", "District": "district", "Indicator": "indicator",
                          "NFHS-5": "nfhs5", "NFHS-4": "nfhs4", "NFHS-5-note": "note5", "NFHS-4-note": "note4"})
db.to_sql("nfhs_long", con, index=False)
cols = ",\n  ".join(f"MAX(CASE WHEN indicator LIKE '{n}. %' THEN nfhs5 END) AS {k}" for k, n in CHOSEN.items())
SQL = f"""SELECT state, state_code, district,
  {cols},
  MAX(CASE WHEN indicator LIKE '73. %' THEN nfhs4 END) AS stunted_pct_nfhs4
FROM nfhs_long
GROUP BY state, state_code, district
ORDER BY state, district;"""
print(SQL)
extract = pd.read_sql(SQL, con)
print("Extract:", extract.shape)
print(extract.head(5).to_string())

# %% Step 4: The same extract with pandas (check that SQL and pandas agree)
pick = long[long["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int).isin(CHOSEN.values())].copy()
pick["num"] = pick["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)
wide = pick.pivot_table(index=["State", "District"], columns="num", values="NFHS-5", aggfunc="max")
wide = wide.rename(columns={n: k for k, n in CHOSEN.items()})
check = extract.set_index(["state", "district"])[list(CHOSEN)]
same = np.allclose(check.sort_index().to_numpy(dtype=float), wide.sort_index()[list(CHOSEN)].to_numpy(dtype=float), equal_nan=True)
print("SQL and pandas give the same numbers:", same)

# %% Step 5: Data dictionary for the extract
full_text = long.drop_duplicates("Indicator").set_index(long.drop_duplicates("Indicator")["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int))["Indicator"]
caution = long[long["NFHS-5-note"].str.startswith("Based on 25-49", na=False)]
caution_n = caution["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int).value_counts()
rows = [{"variable": "state", "nfhs_indicator": "State or UT name as in the file", "unit": "text", "type": "category (21 values)",
         "non_missing": extract["state"].notna().sum(), "missing": 0, "caution_25_49_cases": 0, "min": "", "median": "", "max": ""},
        {"variable": "state_code", "nfhs_indicator": "Two-letter state code", "unit": "text", "type": "category",
         "non_missing": extract["state_code"].notna().sum(), "missing": 0, "caution_25_49_cases": 0, "min": "", "median": "", "max": ""},
        {"variable": "district", "nfhs_indicator": "District name (unique only together with state)", "unit": "text", "type": "identifier",
         "non_missing": extract["district"].notna().sum(), "missing": 0, "caution_25_49_cases": 0, "min": "", "median": "", "max": ""}]
for k, n in list(CHOSEN.items()) + [("stunted_pct_nfhs4", 73)]:
    v = extract[k]
    rows.append({"variable": k, "nfhs_indicator": full_text[n] + (" [NFHS-4, 2015-16]" if k.endswith("nfhs4") else " [NFHS-5, 2019-21]"),
                 "unit": "Rs per delivery" if k == "oop_delivery_rs" else "% of the group named", "type": "numeric",
                 "non_missing": int(v.notna().sum()), "missing": int(v.isna().sum()),
                 "caution_25_49_cases": 0 if k.endswith("nfhs4") else int(caution_n.get(n, 0)),
                 "min": round(v.min(), 1), "median": round(v.median(), 1), "max": round(v.max(), 1)})
dd = pd.DataFrame(rows)
print(dd.drop(columns="nfhs_indicator").to_string(index=False))
dd.to_csv(os.path.join(OUT, "trackC_data_dictionary.csv"), index=False)

# %% Step 6: First look: summary, the states covered, two charts, and save the extract
print(extract[["stunted_pct", "women_10yr_school_pct", "improved_sanitation_pct", "clean_fuel_pct"]].describe().round(1).to_string())
by_state = extract.groupby("state").agg(districts=("district", "count"), mean_stunted=("stunted_pct", "mean"),
                                        max_stunted=("stunted_pct", "max")).round(1).sort_values("mean_stunted", ascending=False)
print(by_state.to_string())
by_state.to_csv(os.path.join(OUT, "trackC_states_covered.csv"))
r = extract[["women_10yr_school_pct", "stunted_pct"]].corr().iloc[0, 1]
print(f"Correlation, women's 10+ years of schooling vs child stunting: {r:.2f}")
change = (extract["stunted_pct"] - extract["stunted_pct_nfhs4"]).describe().round(1)
print("Change in stunting, NFHS-5 minus NFHS-4 (percentage points):", change[["count", "mean", "min", "max"]].to_dict())
top = extract.nlargest(10, "stunted_pct")[["state", "district", "stunted_pct", "women_10yr_school_pct", "improved_sanitation_pct"]]
print(top.to_string(index=False))
top.to_csv(os.path.join(OUT, "trackC_top10_stunting.csv"), index=False)
extract.to_csv(os.path.join(OUT, "trackC_first_extract.csv"), index=False)

fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
ax[0].hist(extract["stunted_pct"].dropna(), bins=25, color="#2747a8")
ax[0].set_xlabel("children under 5 who are stunted (%)"); ax[0].set_ylabel("districts"); ax[0].set_title("Stunting across 341 Phase 1 districts", fontsize=9)
ax[1].scatter(extract["women_10yr_school_pct"], extract["stunted_pct"], s=10, alpha=.6, color="#0d7568")
ax[1].set_xlabel("women with 10+ years of schooling (%)"); ax[1].set_ylabel("stunted (%)"); ax[1].set_title(f"Schooling and stunting, r = {r:.2f}", fontsize=9)
fig.text(0.01, 0.01, "Data: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0. Phase 1 districts only.", fontsize=6.5)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(os.path.join(OUT, "trackC_first_look.png"), dpi=130); plt.close(fig)
print("Saved trackC_first_extract.csv, trackC_data_dictionary.csv, trackC_states_covered.csv, trackC_top10_stunting.csv, trackC_first_look.png")
