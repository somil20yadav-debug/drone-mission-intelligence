# Excel Guide — drone_analytics.xlsx

`python3 src/build_excel.py` se banta hai. Data synthetic sample hai
(seed 42) — README sheet par bhi likha hai.

## Sheets

| Sheet | Kya hai | Rows |
|---|---|---|
| README | Workbook ka sach + Power BI import steps | — |
| Mission_Summary | 1 row per mission: duration, distance, battery, extremes, drain, efficiency | 30 |
| Risk_Assessment | Pre-flight risk score/band + compliance PASS/WARN/FAIL per mission | 30 |
| Battery_Health | Per-pack health %, sag, C-rate, flag | 4 |
| Telemetry_Per_Minute | Per-minute aggregates — Power BI fact table | ~390 |
| Data_Dictionary | Column meanings | 9 |

## Formatting jo lagi hai

- Navy header row, freeze panes, auto-filter har sheet par.
- Conditional formatting Mission_Summary par: landing battery 30% se
  neeche = laal, altitude 120 m se upar = laal, drain rate par
  green-to-red colour scale.

## Power BI mein le jaana

Get Data → Excel → `drone_analytics.xlsx` → Mission_Summary,
Risk_Assessment, Battery_Health, Telemetry_Per_Minute select karo.
Relationships aur DAX `dashboard/data-model.md` + `dax-measures.dax`
mein hain. Dashboard assembly abhi baaki hai (laptop sitting).
