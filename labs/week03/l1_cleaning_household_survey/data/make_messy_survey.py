"""Generate the FICTIONAL messy household-survey extract for Week 3, Lab L1.

The fields are modelled on PLFS / NSS consumption surveys, but every household and every number
is invented by this seeded script. Run it again and you get exactly the same file.

    python make_messy_survey.py      ->  household_survey_messy.csv  (next to this script)

Planted problems (the lab finds and fixes each one):
  exact duplicate rows, near-duplicates (same hh_id, state spelled differently),
  -99 and 9999 codes, some consumption figures typed in Rs thousand, misspelled states,
  inconsistent sector and education labels, impossible ages, numbers stored as text,
  one typing error with extra zeros, one genuinely rich household, missing values, mixed date formats.
"""
import os
import numpy as np
import pandas as pd

SEED = 2026
N = 300
rng = np.random.default_rng(SEED)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "household_survey_messy.csv")

STATES = {  # state: (districts, rural/urban MPCE multiplier, share urban)
    "Maharashtra": (["Pune", "Nashik"], 1.15, 0.50),
    "Bihar": (["Patna", "Gaya"], 0.80, 0.20),
    "Uttar Pradesh": (["Lucknow", "Varanasi"], 0.85, 0.30),
    "Tamil Nadu": (["Chennai", "Madurai"], 1.20, 0.50),
    "West Bengal": (["Howrah", "Bankura"], 0.90, 0.35),
    "Kerala": (["Ernakulam", "Wayanad"], 1.40, 0.45),
}
BASE_MPCE = {"Rural": 3800, "Urban": 6400}          # Rs per person per month (round, fictional)
EDU = ["Illiterate", "Primary", "Secondary", "Higher secondary", "Graduate+"]

state = rng.choice(list(STATES), size=N, p=[.20, .18, .20, .14, .14, .14])
district = np.array([rng.choice(STATES[s][0]) for s in state])
sector = np.array(["Urban" if rng.random() < STATES[s][2] else "Rural" for s in state])
hh_size = np.clip(1 + rng.poisson(np.where(sector == "Rural", 3.6, 3.0)), 1, 12)
edu_idx = np.clip(np.round(rng.normal(np.where(sector == "Urban", 2.6, 1.6), 1.1)), 0, 4).astype(int)
mult = np.array([STATES[s][1] for s in state])
mpce = np.array([BASE_MPCE[x] for x in sector]) * mult * np.exp(0.12 * (edu_idx - 2) + rng.normal(0, 0.42, N))
cons = np.round(mpce * hh_size, -1)                 # household monthly consumption, Rs
age = np.clip(np.round(rng.normal(47, 12, N)), 21, 88).astype(int)
landless = rng.random(N) < np.where(sector == "Rural", 0.40, 0.92)
land = np.where(landless, 0.0, np.round(rng.lognormal(0.3, 0.8, N), 2))
start = pd.Timestamp("2022-08-01")
dates = [start + pd.Timedelta(days=int(d)) for d in rng.integers(0, 365, N)]

df = pd.DataFrame({
    "hh_id": [f"HH{1001 + i}" for i in range(N)],
    "state": state, "district": district, "sector": sector,
    "hh_size": hh_size.astype(object), "monthly_cons_rs": cons.astype(object),
    "head_age": age.astype(object), "head_education": [EDU[i] for i in edu_idx],
    "land_acres": land.astype(object), "survey_date": [d.strftime("%Y-%m-%d") for d in dates],
})

pool = list(rng.permutation(N))                    # draw planted rows without overlap
take = lambda k: [pool.pop() for _ in range(k)]

# 1. one genuinely rich urban household and one typing error with two extra zeros
rich = int(np.flatnonzero((state == "Maharashtra") & (sector == "Urban"))[0]); pool.remove(rich)
df.loc[rich, ["district", "hh_size", "monthly_cons_rs", "head_education", "land_acres", "head_age"]] = ["Pune", 4, 485000.0, "Graduate+", 25.0, 58]
typo = int(np.flatnonzero((state == "Bihar") & (sector == "Rural"))[0]); pool.remove(typo)
df.loc[typo, ["district", "hh_size", "monthly_cons_rs", "head_education", "land_acres"]] = ["Gaya", 5, 1180000.0, "Illiterate", 0.0]
# 2. consumption typed in Rs thousand (12 rows)
for i in take(12):
    df.loc[i, "monthly_cons_rs"] = round(float(df.loc[i, "monthly_cons_rs"]) / 1000, 1)
# 3. numbers stored as text: '12,450' and 'Rs 9800'
for i in take(10):
    df.loc[i, "monthly_cons_rs"] = f"{int(float(df.loc[i, 'monthly_cons_rs'])):,}"
for i in take(4):
    df.loc[i, "monthly_cons_rs"] = f"Rs {int(float(df.loc[i, 'monthly_cons_rs']))}"
for i, w in zip(take(2), ["five", "six"]):
    df.loc[i, "hh_size"] = w
# 4. special codes: -99 = not reported, 9999 = don't know
for i in take(5): df.loc[i, "monthly_cons_rs"] = -99
for i in take(6): df.loc[i, "head_age"] = -99
for i in take(5): df.loc[i, "land_acres"] = -99
for i in take(3): df.loc[i, "land_acres"] = 9999
# 5. impossible ages for a household head
for i, a in zip(take(3), [7, 150, 210]): df.loc[i, "head_age"] = a
# 6. missing values (blank cells). Consumption is missing more often in urban households (MAR).
urban_pool = [i for i in pool if df.loc[i, "sector"] == "Urban"]
rural_pool = [i for i in pool if df.loc[i, "sector"] == "Rural"]
for i in urban_pool[:10] + rural_pool[:4]:
    df.loc[i, "monthly_cons_rs"] = np.nan; pool.remove(i)
for i in take(15): df.loc[i, "head_education"] = np.nan
for i in take(6): df.loc[i, "land_acres"] = np.nan
# 7. inconsistent labels
VARIANTS = {"Maharashtra": ["Maharastra", "maharashtra", "MAHARASHTRA"], "Tamil Nadu": ["Tamilnadu", "Tamil Nadu ", "TN"],
            "West Bengal": ["W. Bengal", "West Bangal"], "Uttar Pradesh": ["UP", "Uttar pradesh"],
            "Bihar": ["Bihar ", "bihar"], "Kerala": ["Kerela"]}
for i in take(26):
    s = df.loc[i, "state"]; df.loc[i, "state"] = rng.choice(VARIANTS[s])
SEC_V = {"Rural": ["rural", "R", "RURAL"], "Urban": ["urban", "U", "Urban "]}
for i in take(14):
    s = df.loc[i, "sector"]; df.loc[i, "sector"] = rng.choice(SEC_V[s])
EDU_V = {"Graduate+": ["graduate", "Grad"], "Higher secondary": ["Higher Secondary", "HSC"], "Secondary": ["Sec"], "Primary": ["primary"], "Illiterate": ["illiterate"]}
for i in take(12):
    e = df.loc[i, "head_education"]
    if isinstance(e, str): df.loc[i, "head_education"] = rng.choice(EDU_V[e])
# 8. mixed date formats
for i in take(40):
    d = pd.Timestamp(df.loc[i, "survey_date"]); df.loc[i, "survey_date"] = d.strftime("%d/%m/%Y")
for i in take(15):
    d = pd.Timestamp(df.loc[i, "survey_date"]); df.loc[i, "survey_date"] = d.strftime("%d-%b-%Y")
# 9. duplicates: 8 exact copies, and 2 copies with the state spelled differently
dups = df.loc[rng.choice(N, 8, replace=False)]
clean_state_rows = [i for i in rng.permutation(N) if df.loc[i, "state"] in ("Maharashtra", "Bihar")][:2]
near = df.loc[clean_state_rows].copy()
near["state"] = near["state"].map({"Maharashtra": "Maharastra", "Bihar": "bihar"})
df = pd.concat([df, dups, near], ignore_index=True)
df = df.sample(frac=1, random_state=SEED).reset_index(drop=True)   # shuffle so copies are not together

df.to_csv(OUT, index=False)
print(f"wrote {OUT}: {len(df)} rows, {df.shape[1]} columns (FICTIONAL data, seed {SEED})")
