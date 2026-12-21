# Resume Bullets — Drone Mission Intelligence

Sirf asli, verifiable numbers. Synthetic data ka sach bullet mein hi hai —
interviewer poochhe to ye strength hai, kamzori nahi: "mere paas apna
drone nahi hai, isliye physics-based generator banaya, pipeline real log
ke liye ready hai."

## Drone + Data resume ke liye (pick 3-4)

- Built a drone flight-telemetry analytics pipeline (Python, SQL, Pandas)
  processing 22,106 one-hertz telemetry rows across 30 sample missions —
  cleaning, anomaly flagging, mission summaries and 12 SQL analysis
  queries in SQLite.
- Designed a documented, seeded physics-based telemetry generator (LiPo
  discharge/sag model, wind, GPS, RC signal) producing labelled synthetic
  sample data, since I do not own a drone; the same schema accepts real
  DJI/RPTO logs without code changes.
- Implemented pre-flight mission risk scoring (0-100 from wind, battery
  health, GPS, distance, altitude) and compliance checks against 120 m
  AGL ceiling, 500 m VLOS radius and 30% battery reserve; the engine
  flagged all injected violation cases in the sample set.
- Built battery-health analysis (drain %/min, voltage sag, C-rate,
  equivalent cycles, retire flag) that separated a 205-cycle pack
  (83.6% health, 1.44 V avg sag) from newer packs.
- Found wind speed vs battery drain correlation r = 0.73 in sample data;
  produced 5 EDA charts, a formatted Excel workbook and a Power BI data
  model with DAX measures (dashboard assembly in progress).
- 11 automated tests (pytest) covering generator physics, cleaning,
  risk scoring, compliance and battery math — all passing.

## Drone-only resume line (pilot side, alag se)

- Licensed RPC drone pilot; built telemetry analytics tooling applying
  flight-operations knowledge (battery management, VLOS, altitude
  limits, pre-flight risk) to data analysis.

## Kabhi mat likhna

- "100 flying hours" — logbook ~4.5-5 hours hai, wahi sach hai.
- Synthetic missions ko real flights / real client work mat bano.
- Power BI dashboard "built" mat likho jab tak laptop par ban na jaye —
  abhi "data model + DAX ready" hi sach hai.
