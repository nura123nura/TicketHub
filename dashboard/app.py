import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

st.set_page_config(page_title="TicketHub — жоба дашборды", layout="wide")
st.title("TicketHub — жоба дашборды")

milestones = pd.read_csv(DATA / "milestones.csv")
budget = pd.read_csv(DATA / "budget_actual.csv")
risks = pd.read_csv(DATA / "risks.csv")
deps = pd.read_csv(DATA / "dependencies.csv")
flow = pd.read_csv(DATA / "sprint_flow.csv")

done = (milestones["status"] == "done").mean() * 100
plan, fact = budget["plan"].sum(), budget["fact"].sum()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Белестер орындалды", f"{done:.0f}%")
spent, planned = f"{fact:,} ₸".replace(",", " "), f"жоспар {plan:,} ₸".replace(",", " ")
c2.metric("Нақты шығын (оқу жобасы)", spent, planned, delta_color="off")
c3.metric("Ашық тәуекелдер (score ≥ 12)", int((risks["score"] >= 12).sum()))
c4.metric("Throughput (соңғы спринт)", int(flow.iloc[-1]["throughput"]))

st.subheader("Белестер")
st.dataframe(milestones, hide_index=True, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Ағын метрикалары")
    st.bar_chart(flow.set_index("sprint")[["throughput"]])
    st.line_chart(flow.set_index("sprint")[["cycle_time_p85", "cycle_time_avg"]])
with right:
    st.subheader("Бюджет: жоспар / факт")
    st.bar_chart(budget.set_index("item")[["plan", "fact"]])

dora_file = ROOT / "reports" / "dora.json"
st.subheader("DORA")
if dora_file.exists():
    dora = json.loads(dora_file.read_text())
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Deploy / апта", dora["deployment_frequency_per_week"])
    d2.metric("Lead time, сағ", dora["lead_time_hours_median"])
    d3.metric("Change failure rate", dora["change_failure_rate"])
    d4.metric("Time to restore, сағ", dora["time_to_restore_hours_median"])
else:
    st.info("reports/dora.json жоқ: `python scripts/dora.py --repo <owner>/TicketHub` іске қосыңыз.")

st.subheader("Топ-тәуекелдер")
st.dataframe(risks.sort_values("score", ascending=False).head(5), hide_index=True, use_container_width=True)
st.subheader("Тәуелділіктер")
st.dataframe(deps, hide_index=True, use_container_width=True)
