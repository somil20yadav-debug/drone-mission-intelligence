# Power BI Data Model — Drone Mission Intelligence

Status: model design taiyaar hai, dashboard assembly laptop sitting mein
hogi. Abhi koi dashboard exist nahi karta — claim mat karna.

## Tables (Excel workbook se import)

| Table | Source sheet | Grain |
|---|---|---|
| MissionSummary | Mission_Summary | 1 row / mission (30) |
| RiskAssessment | Risk_Assessment | 1 row / mission (30) |
| BatteryHealth | Battery_Health | 1 row / battery pack (4) |
| TelemetryMinute | Telemetry_Per_Minute | 1 row / mission-minute (~390) |

## Relationships

- MissionSummary[mission_id] 1 → * TelemetryMinute[mission_id]
- MissionSummary[mission_id] 1 → 1 RiskAssessment[mission_id]
- BatteryHealth[battery_id] 1 → * MissionSummary[battery_id]

Teeno single-direction filter (dimension → fact). MissionSummary ko
centre mein rakho; RiskAssessment ko MissionSummary se merge bhi kar
sakte ho Power Query mein agar model simple rakhna hai.

## Suggested page layout (assembly ke time)

Dark navy + cyan theme (defence project jaisa premium feel):
- KPI cards: Total Missions, Avg Drain %/min, Compliance FAILs,
  Avg Risk Score.
- Bar: drain %/min by mission type. Scatter: wind vs drain.
- Line: battery % by minute (TelemetryMinute, mission slicer).
- Table: missions with risk band + failed checks (conditional format).
- Battery health card per pack with flag.
- Har page par chhota note: "Synthetic sample data (seed 42)".
