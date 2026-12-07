"""Week 2 Wednesday activity, Step 3: check a card sort against the CRISP-DM answer key.
Write your answers in data/my_sort.csv with two columns: card,phase (phase names as in the sheet).
If that file does not exist, the script prints the answer key grouped by phase.
Run:  python code/step3_check_sort.py
"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()  # works as a script and in Jupyter
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
PHASES = ["Business understanding", "Data understanding", "Data preparation", "Modelling", "Evaluation", "Deployment"]

# [c1] The answer key, grouped by phase
cards = pd.read_csv(os.path.join(DATA, "crispdm_cards.csv"))
print("=== [c1] Cards per phase ===")
print(cards.groupby("phase").size().reindex(PHASES).rename("cards").to_string(), "\n")

# [c2] Score a sort, if there is one
print("=== [c2] Score ===")
mine_path = os.path.join(DATA, "my_sort.csv")
if os.path.exists(mine_path):
    mine = pd.read_csv(mine_path)
    m = cards.merge(mine, on="card", suffixes=("", "_mine"), how="left")
    m["right"] = m.phase == m.phase_mine
    print(f"{int(m.right.sum())} of {len(m)} cards in the right phase")
    print(m.loc[~m.right, ["card", "task", "phase_mine", "phase"]].to_string(index=False))
else:
    print("No data/my_sort.csv yet. The answer key is:")
    key = cards[["card", "phase", "crisp_dm_task"]]
    key.to_csv(os.path.join(OUT, "c1_answer_key.csv"), index=False)
    print(key.to_string(index=False))
