import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Predictive Maintenance Risk Dashboard",
    page_icon="🛠️",
    layout="wide"
)

DATA_PATH = Path("data/asset_maintenance_data.csv")

@st.cache_data
def load_data():
    if not DATA_PATH.exists():
        st.error("Data file not found. Run: python generate_data.py")
        st.stop()
    return pd.read_csv(DATA_PATH)

df = load_data()

st.title("Predictive Maintenance Risk Dashboard")
st.caption("Portfolio proof-of-concept | Simulated asset maintenance data | Risk scoring and maintenance prioritization")

with st.sidebar:
    st.header("Filters")
    equipment_filter = st.multiselect("Equipment type", sorted(df["equipment_type"].unique()), default=sorted(df["equipment_type"].unique()))
    site_filter = st.multiselect("Site", sorted(df["site"].unique()), default=sorted(df["site"].unique()))
    risk_filter = st.multiselect("Risk level", ["Low", "Medium", "High", "Critical"], default=["Low", "Medium", "High", "Critical"])

filtered = df[
    df["equipment_type"].isin(equipment_filter)
    & df["site"].isin(site_filter)
    & df["risk_level"].isin(risk_filter)
]

high_risk_assets = int(filtered["risk_level"].isin(["High", "Critical"]).sum())
total_downtime = round(filtered["downtime_hours_30d"].sum(), 1)
avg_risk = round(filtered["risk_score"].mean(), 1) if len(filtered) else 0
avg_mtbf = round(filtered["mtbf_hours"].mean(), 1) if len(filtered) else 0

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Assets monitored", len(filtered))
kpi2.metric("High/Critical risk", high_risk_assets)
kpi3.metric("Total downtime hours", total_downtime)
kpi4.metric("Average MTBF hours", avg_mtbf)

st.divider()

col1, col2 = st.columns(2)

with col1:
    risk_counts = filtered["risk_level"].value_counts().reindex(["Low", "Medium", "High", "Critical"]).reset_index()
    risk_counts.columns = ["risk_level", "asset_count"]
    fig = px.bar(
        risk_counts,
        x="risk_level",
        y="asset_count",
        title="Risk level distribution",
        labels={"risk_level": "Risk level", "asset_count": "Asset count"}
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    equipment_risk = (
        filtered.groupby("equipment_type", as_index=False)
        .agg(avg_risk_score=("risk_score", "mean"))
        .sort_values("avg_risk_score", ascending=True)
    )
    fig = px.bar(
        equipment_risk,
        x="avg_risk_score",
        y="equipment_type",
        orientation="h",
        title="Average risk score by equipment type",
        labels={"avg_risk_score": "Average risk score", "equipment_type": "Equipment type"}
    )
    st.plotly_chart(fig, use_container_width=True)

col3, col4 = st.columns(2)

with col3:
    fig = px.scatter(
        filtered,
        x="fault_count_30d",
        y="downtime_hours_30d",
        size="risk_score",
        color="risk_level",
        hover_data=["asset_id", "site", "equipment_type", "recommended_action"],
        title="Fault frequency vs downtime",
        labels={
            "fault_count_30d": "Fault count, last 30 days",
            "downtime_hours_30d": "Downtime hours, last 30 days"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

with col4:
    fig = px.scatter(
        filtered,
        x="mtbf_hours",
        y="risk_score",
        size="sensor_alerts_30d",
        color="criticality",
        hover_data=["asset_id", "equipment_type", "risk_level"],
        title="Reliability view: MTBF vs risk score",
        labels={
            "mtbf_hours": "MTBF hours",
            "risk_score": "Risk score"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Top assets requiring maintenance attention")
top_assets = filtered.sort_values("risk_score", ascending=False).head(20)
st.dataframe(
    top_assets[
        [
            "asset_id",
            "site",
            "equipment_type",
            "criticality",
            "risk_score",
            "risk_level",
            "fault_count_30d",
            "minor_stops_30d",
            "downtime_hours_30d",
            "mtbf_hours",
            "maintenance_overdue_days",
            "sensor_alerts_30d",
            "recommended_action"
        ]
    ],
    use_container_width=True
)
