# Power BI Build Guide — laptop sitting ke liye

Dashboard abhi bana nahi hai. Ye guide us din ke liye hai jab Somil
laptop par baithega. Time andaaza: 45-60 minute.

## Steps

1. Repo laptop par lo, `python3 src/build_excel.py` chala kar fresh
   `drone_analytics.xlsx` banao (ya repo wali file use karo).
2. Power BI Desktop → Get Data → Excel → workbook select karo →
   Mission_Summary, Risk_Assessment, Battery_Health,
   Telemetry_Per_Minute tick karo → Load.
3. Model view mein tables ke naam badlo: MissionSummary, RiskAssessment,
   BatteryHealth, TelemetryMinute (DAX inhi naamon par hai).
4. Relationships banao (`data-model.md` wali 3). Auto-detect galat
   relationship banaye to delete karke haath se banao.
5. `dax-measures.dax` se ek-ek measure paste karo (Modeling → New
   measure). Har measure ke baad ek card par test kar lo.
6. Page banao `data-model.md` ke layout par: 4 KPI card upar, phir
   drain-by-type bar, wind-vs-drain scatter, battery-by-minute line
   (mission slicer ke saath), risk table, battery health cards.
7. Theme: dark navy background, cyan accent. Har page ke neeche chhota
   text: "Synthetic sample data (seed 42) — pipeline demo".
8. Screenshot lo, `docs/dashboard.png` naam se repo mein daalo, README
   status checkbox tick karo. Tabhi resume mein "Power BI dashboard"
   likhna — usse pehle nahi.
