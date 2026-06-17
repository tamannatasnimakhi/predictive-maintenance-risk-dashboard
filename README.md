# Predictive Maintenance Risk Dashboard

Portfolio proof-of-concept for **asset risk scoring**, **maintenance prioritization**, and **data-driven service diagnostics**.

## Project Summary

This project simulates maintenance and service signals from intralogistics equipment and converts them into a practical risk-prioritization dashboard.

It is designed for business-technology contexts such as:
- Customer Diagnostic Center
- service operations
- predictive maintenance
- asset reliability monitoring
- technical support prioritization

## Keywords

Predictive maintenance • asset risk scoring • fault frequency • downtime monitoring • MTBF • sensor alerts • maintenance prioritization • service diagnostics • operational decision support

## Tools

Python • Pandas • Streamlit • Plotly • CSV • risk scoring logic

## Business Questions

- Which assets need immediate diagnostic review?
- Which equipment types show higher operational risk?
- How are faults, downtime, and MTBF connected?
- Where should maintenance attention be prioritized?
- Which assets may create service or reliability pressure?

## Features

- Simulated asset maintenance dataset
- Weighted risk score
- Risk level classification
- Fault and downtime monitoring
- MTBF-based reliability view
- Maintenance overdue tracking
- Recommended action logic
- Interactive dashboard filters

## Project Structure

```text
predictive-maintenance-risk-dashboard/
│
├── app.py
├── generate_data.py
├── requirements.txt
├── README.md
│
├── data/
│   └── asset_maintenance_data.csv
│
├── outputs/
│   ├── equipment_risk_matrix.csv
│   ├── equipment_risk_summary.csv
│   └── risk_scored_assets.csv
│
└── assets/
    ├── risk_level_distribution.png
    └── top_high_risk_assets.png
```

## How to Run

```bash
pip install -r requirements.txt
python generate_data.py
streamlit run app.py
```

## Portfolio Note

This project uses simulated data. It demonstrates how maintenance and service signals can be transformed into a prioritization dashboard for operational decision-making.
