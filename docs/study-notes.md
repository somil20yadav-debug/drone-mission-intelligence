# Study Notes — Drone Mission Intelligence (15 minute read)

Simple English. Ek baar padh lo, project tumhara ho jayega.

## Ek line mein project
Drone ki flight data (telemetry) ko analyse karke batata hai: battery
kitni tez khatam hoti hai, mission safe tha ya nahi, aur battery purani
to nahi ho gayi.

## Data kahan se aaya (sach)
Tumhare paas apna drone nahi hai, flight logs nahi hain. Isliye data
**synthetic** hai — ek generator program ne physics ke rules se banaya:
- 30 sample missions, har second ek row = 22,106 rows.
- Battery: current khinchne se charge girta hai. Purani battery ka
  voltage load par zyada girta hai (sag).
- Hawa (wind) zyada = motor zyada zor = battery tez khatam.
- Seed 42 fixed hai, matlab har baar wahi data banta hai. Reproducible.
- Kuch missions mein jaan-boojh kar galtiyaan daali: tez hawa, GPS drop,
  120 m se upar, 500 m se door, low battery landing. Taaki system unhe
  pakadna seekhe — aur pakadta hai.

## Pipeline (data ka safar)
1. `generate_data.py` — data banata hai (3 CSV).
2. `check_data.py` — saaf karta hai: duplicate hataye, galat values
   range mein laaye (ginti report mein), har row par anomaly flag.
   Mission summary bhi banata hai — 1 row per mission.
3. `build_db.py` — SQLite database `drone.db`.
4. `queries.sql` — 12 sawal SQL mein. Jawab `docs/sql-results.md` mein.
5. `eda.py` — pandas analysis + 5 chart. Risk aur battery tables bhi.
6. `build_excel.py` — Excel workbook, Power BI ke liye taiyaar.
7. Tests — 11 test, sab pass. Code sahi hai iska proof.

## Teen dimaag wale hisse
- **Risk score** (`risk.py`): udne se pehle 0-100 score. Hawa 30 number,
  battery health 25, GPS 20, doori 15, unchai 10. 75+ = NO-GO, mat udo.
- **Compliance**: udne ke baad check — 120 m se upar gaya? 500 m se door?
  Battery 30% se neeche land hua? PASS / WARN / FAIL.
- **Battery health** (`battery.py`): drain %/min, voltage sag, C-rate.
  BAT-03 purani hai (205 cycle) — health 83.6%, sag dugna, flag
  RETIRE_SOON. Matlab: is battery ko ab retire karo.

## Yaad rakhne wale number
- 30 missions, 22,106 rows, 12 SQL queries, 11 tests, 5 charts.
- Average drain 3.45 %/min. Hawa vs drain correlation 0.73.
- 5 compliance FAIL pakde gaye (injected galtiyaan).
- Ye sab sample data ke number hain — real flight ke nahi. Interview
  mein ye sach bolna hi tumhari strength hai.

## Baaki kaam
- Power BI dashboard: model + DAX taiyaar hai (`dashboard/`), laptop par
  baith kar banana baaki hai. Banne se pehle "dashboard banaya" mat bolo.
- GitHub repo + push: tumhare approval ke baad.
- Real log mile (RPTO/DJI) to same schema mein daalo, sab chalega.
