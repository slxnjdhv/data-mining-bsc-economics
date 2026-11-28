# Week 4 · Lab L1 · OPTIONAL EXTENSION: the same dashboard as an interactive web app with Streamlit.
#
# NOT RUN HERE. Streamlit is open source (Apache 2.0) but it is NOT installed on the lab PCs, so this file was not run
# when the lab materials were built and no output from it appears in the report. It is offered as an extension only.
#
# To try it on your own laptop:
#     pip install streamlit           (in the Anaconda Prompt, or a terminal)
#     streamlit run optional_streamlit_dashboard.py
# A browser tab opens with the dashboard. Press Ctrl+C in the terminal to stop it.
# It reads ../outputs/districts_wide_for_calc.csv, so run lab_l1_eda_dashboard.py first.
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(HERE, "..", "outputs", "districts_wide_for_calc.csv"))

st.set_page_config(page_title="NFHS-5 stunting dashboard", layout="wide")
st.title("Child stunting in NFHS-5 Phase 1 districts")
st.caption("Data: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0. Phase 1 districts only.")

# one control: which states to show (default: all)
states = sorted(df["State"].unique())
pick = st.multiselect("States", states, default=states)
d = df[df["State"].isin(pick)]
if d.empty:
    st.warning("Choose at least one state.")
    st.stop()

# KPI tiles
k1, k2, k3, k4 = st.columns(4)
k1.metric("Districts", len(d))
k2.metric("Median stunting", f"{d['stunted_pct'].median():.1f}%")
k3.metric("Districts with 40%+ stunted", int((d["stunted_pct"] >= 40).sum()))
k4.metric("r: women's schooling vs stunting", f"{d['women_school10_pct'].corr(d['stunted_pct']):.2f}")

left, right = st.columns(2)
with left:
    st.subheader("Mean stunting by state (%)")
    st.bar_chart(d.groupby("State")["stunted_pct"].mean().sort_values())
with right:
    st.subheader("Schooling and stunting (association, not cause)")
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.regplot(data=d, x="women_school10_pct", y="stunted_pct", ax=ax, scatter_kws={"s": 12, "alpha": .5})
    st.pyplot(fig)

st.subheader("Ten districts with the highest stunting")
st.dataframe(d.nlargest(10, "stunted_pct")[["State", "District", "stunted_pct", "women_school10_pct"]], hide_index=True)
