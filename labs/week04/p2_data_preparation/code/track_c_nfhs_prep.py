# Week 4 · Studio P2 · Track C (district development): data-preparation checks on NFHS-5 Phase 1 districts.
# Input : ../../l1_eda_nfhs_dashboard/data/nfhs5_districts_long.csv (IIPS/MoHFW fact sheets, compiled by Pratap Vardhan, CC BY 4.0)
# Output: ../outputs/trackC_*
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
FILE = os.path.join(HERE, "..", "..", "l1_eda_nfhs_dashboard", "data", "nfhs5_districts_long.csv")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 130)

# %% Step 1: Notes, missing values and keys in the long file
long = pd.read_csv(FILE)
long["num"] = long["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)
note = long["NFHS-5-note"].fillna("")
print("Rows:", len(long), "| districts (state + district):", long[["State", "District"]].drop_duplicates().shape[0],
      "| district names:", long["District"].nunique())
print("District names used in two states:", long.groupby("District")["State"].nunique().loc[lambda s: s > 1].index.tolist())
print("NFHS-5 values 'not shown' (fewer than 25 cases):", int(note.str.startswith("Percentage not shown").sum()),
      "| of these still carrying a number:", int((note.str.startswith("Percentage not shown") & long["NFHS-5"].notna()).sum()))
print("NFHS-5 values based on 25-49 cases (caution):", int(note.str.startswith("Based on 25-49").sum()))
print("Missing NFHS-5 values:", int(long["NFHS-5"].isna().sum()), "| missing NFHS-4 values:", int(long["NFHS-4"].isna().sum()))
no4_d = long.groupby(["State", "District"])["NFHS-4"].apply(lambda s: s.isna().all()).sum()
no4_i = long.groupby("num")["NFHS-4"].apply(lambda s: s.isna().all()).sum()
print(f"Districts with no NFHS-4 value at all: {no4_d} | indicators with no NFHS-4 value in any district: {no4_i}")
worst = long.assign(caution=note.str.startswith("Based on 25-49"), missing=long["NFHS-5"].isna()).groupby("num")[["caution", "missing"]].sum()
print("Indicators with the most caution or missing values:")
print(worst.assign(total=worst.sum(axis=1)).sort_values("total", ascending=False).head(5).to_string())

# %% Step 2: Pivot to one row per district and record the quality flags as columns
IND = {73: "stunted_pct", 74: "wasted_pct", 15: "women_school10_pct", 10: "clean_fuel_pct", 9: "sanitation_pct",
       81: "child_anaemia_pct", 49: "full_vaccination_pct", 39: "oop_delivery_rs"}
c = long[long["num"].isin(IND)].copy()
c["value"] = c["NFHS-5"].mask(c["NFHS-5-note"].fillna("").str.startswith("Percentage not shown"))
wide = c.pivot_table(index=["State", "District"], columns="num", values="value").rename(columns=IND)[list(IND.values())]
flags = c.assign(caution=c["NFHS-5-note"].fillna("").str.startswith("Based on 25-49")).pivot_table(index=["State", "District"], columns="num", values="caution", aggfunc="max")
for k in (49, 39):
    wide[f"{IND[k]}_caution"] = flags[k].astype(int)
wide = wide.reset_index()
print("Wide:", wide.shape)
print(wide.isna().sum().loc[lambda s: s > 0].to_string())
print(wide[[f"{IND[k]}_caution" for k in (49, 39)]].sum().to_string())
wide.to_csv(os.path.join(OUT, "trackC_prepared.csv"), index=False)
print("Saved trackC_prepared.csv")
