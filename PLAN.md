# Plan — Drone Mission Intelligence

Goal: ek data project jo Somil ke dono side dikhaye — licensed RPC drone
pilot + data analyst. Telemetry analytics, risk/compliance, battery health.

## Honesty lock

- Somil ke paas apna drone / flight logs nahi hain. Data SYNTHETIC hai,
  seeded physics generator se, har jagah labelled. Kabhi real flight
  claim nahi. Resume numbers sirf pipeline ke asli numbers (rows, queries,
  tests, modules).
- Power BI dashboard abhi bana nahi hai — model + DAX + guide taiyaar hai,
  assembly laptop sitting mein hogi. Pehle se claim nahi.

## Modules (sab complete, ek go mein)

1. Generator — 30 missions, 1 Hz telemetry, physics (LiPo OCV/sag, wind,
   GPS, signal), injected anomalies (gust, GPS drop, sag, geofence,
   altitude, low battery).
2. Cleaning + DQ — schema, dedupe, physical ranges, battery monotone,
   anomaly flags, report.
3. SQLite + 12 SQL queries + results doc.
4. EDA — pandas, 5 charts, insights with real run numbers.
5. Risk scoring (pre-flight 0-100) + compliance (120 m, VLOS 500 m,
   30% reserve, GPS, wind).
6. Battery health — drain, sag, C-rate, cycle estimate, health flag.
7. Excel workbook — formatted, Power BI ready.
8. Tests — 11 pytest, sab pass.
9. Docs — README, insights, resume bullets, viva Q&A, study notes,
   excel guide, dashboard model/DAX/guide.

## Baaki (Somil ke saath)

- Power BI dashboard assembly (laptop) + screenshot repo mein.
- GitHub repo banana + push (Somil approve karega).
- Real RPTO/DJI log mile to same schema mein daal kar re-run.
