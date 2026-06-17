from pathlib import Path
import numpy as np
import pandas as pd

np.random.seed(71)

DATA_DIR = Path("data")
OUTPUT_DIR = Path("outputs")
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

equipment_types = [
    "Conveyor system",
    "Sortation unit",
    "Palletizer",
    "Packaging line",
    "Loading system",
    "Baggage handling unit"
]

sites = [
    "Airport baggage facility",
    "Parcel distribution center",
    "Manufacturing plant",
    "Warehouse hub",
    "Bulk material terminal"
]

criticality_levels = ["Low", "Medium", "High", "Critical"]

rows = []
for i in range(1, 181):
    equipment_type = np.random.choice(equipment_types)
    site = np.random.choice(sites)
    criticality = np.random.choice(criticality_levels, p=[0.15, 0.35, 0.34, 0.16])

    base_fault = {
        "Conveyor system": 5,
        "Sortation unit": 7,
        "Palletizer": 4,
        "Packaging line": 5,
        "Loading system": 6,
        "Baggage handling unit": 8
    }[equipment_type]

    criticality_factor = {"Low": 0.75, "Medium": 1.00, "High": 1.30, "Critical": 1.60}[criticality]

    fault_count = np.random.poisson(base_fault * criticality_factor)
    minor_stops = np.random.poisson(fault_count * 1.6 + 3)
    downtime = max(0, np.random.normal(loc=fault_count * 1.9 + minor_stops * 0.25, scale=4.0))
    response_time = max(0.5, np.random.normal(loc=3.5 + fault_count * 0.30, scale=1.1))
    mtbf_hours = max(8, np.random.normal(loc=240 - fault_count * 12, scale=35))
    maintenance_overdue_days = max(0, int(np.random.normal(loc=fault_count * 1.5, scale=8)))
    sensor_alerts = np.random.poisson(fault_count * 1.4 + minor_stops * 0.3 + 2)
    operating_hours = max(500, int(np.random.normal(loc=4300, scale=850)))
    energy_variance_pct = max(0, np.random.normal(loc=fault_count * 1.1, scale=5))
    spare_parts_delay_flag = np.random.choice([0, 1], p=[0.78, 0.22])

    rows.append({
        "asset_id": f"ASSET-{i:03d}",
        "site": site,
        "equipment_type": equipment_type,
        "criticality": criticality,
        "operating_hours_12m": operating_hours,
        "fault_count_30d": int(fault_count),
        "minor_stops_30d": int(minor_stops),
        "downtime_hours_30d": round(float(downtime), 2),
        "avg_response_time_hours": round(float(response_time), 2),
        "mtbf_hours": round(float(mtbf_hours), 2),
        "maintenance_overdue_days": int(maintenance_overdue_days),
        "sensor_alerts_30d": int(sensor_alerts),
        "energy_variance_pct": round(float(energy_variance_pct), 2),
        "spare_parts_delay_flag": int(spare_parts_delay_flag)
    })

df = pd.DataFrame(rows)

def normalize_high_risk(series):
    max_value = series.max()
    if max_value == 0:
        return series * 0
    return series / max_value

def normalize_low_risk(series):
    max_value = series.max()
    if max_value == 0:
        return series * 0
    return 1 - (series / max_value)

criticality_score = df["criticality"].map({"Low": 0.25, "Medium": 0.50, "High": 0.75, "Critical": 1.00})

df["risk_score"] = (
    normalize_high_risk(df["fault_count_30d"]) * 18
    + normalize_high_risk(df["minor_stops_30d"]) * 10
    + normalize_high_risk(df["downtime_hours_30d"]) * 20
    + normalize_high_risk(df["avg_response_time_hours"]) * 8
    + normalize_low_risk(df["mtbf_hours"]) * 12
    + normalize_high_risk(df["maintenance_overdue_days"]) * 12
    + normalize_high_risk(df["sensor_alerts_30d"]) * 8
    + normalize_high_risk(df["energy_variance_pct"]) * 5
    + df["spare_parts_delay_flag"] * 4
    + criticality_score * 3
).round(1)

df["risk_level"] = pd.cut(
    df["risk_score"],
    bins=[-1, 35, 60, 80, 110],
    labels=["Low", "Medium", "High", "Critical"]
)

def recommended_action(row):
    actions = []
    if row["risk_level"] == "Critical":
        actions.append("Immediate diagnostic review")
    if row["fault_count_30d"] >= 10:
        actions.append("Analyze recurring fault pattern")
    if row["downtime_hours_30d"] >= 18:
        actions.append("Prioritize downtime reduction")
    if row["maintenance_overdue_days"] >= 20:
        actions.append("Schedule overdue maintenance")
    if row["mtbf_hours"] < 150:
        actions.append("Review reliability trend")
    if row["spare_parts_delay_flag"] == 1:
        actions.append("Check spare-parts availability")
    if not actions:
        actions.append("Continue monitoring")
    return " | ".join(actions)

df["recommended_action"] = df.apply(recommended_action, axis=1)

df.to_csv(DATA_DIR / "asset_maintenance_data.csv", index=False)

risk_assets = df.sort_values("risk_score", ascending=False)
risk_assets.to_csv(OUTPUT_DIR / "risk_scored_assets.csv", index=False)

equipment_summary = df.groupby("equipment_type", as_index=False).agg(
    assets=("asset_id", "count"),
    avg_risk_score=("risk_score", "mean"),
    avg_downtime_hours=("downtime_hours_30d", "mean"),
    total_faults=("fault_count_30d", "sum"),
    avg_mtbf_hours=("mtbf_hours", "mean"),
    critical_assets=("risk_level", lambda x: (x == "Critical").sum())
)
equipment_summary[["avg_risk_score", "avg_downtime_hours", "avg_mtbf_hours"]] = equipment_summary[["avg_risk_score", "avg_downtime_hours", "avg_mtbf_hours"]].round(1)
equipment_summary.to_csv(OUTPUT_DIR / "equipment_risk_summary.csv", index=False)

risk_matrix = df.groupby(["equipment_type", "risk_level"], observed=False).size().reset_index(name="asset_count")
risk_matrix.to_csv(OUTPUT_DIR / "equipment_risk_matrix.csv", index=False)

print("Generated predictive maintenance dataset and outputs.")
