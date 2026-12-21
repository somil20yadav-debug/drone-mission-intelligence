# Insights — Drone Mission Intelligence

Numbers synthetic sample data (30 missions, 22,106 rows, seed 42) se hain.
Ye pipeline ke findings hain, real flights ke nahi. Asli seekh ye hai ki
system kya pakad sakta hai jab real log aayega.

## 1. Hawa = battery ka sabse bada dushman
Wind vs drain correlation r = 0.73. Average drain 3.45 %/min, par sabse
tez hawa wali mission (M003, avg wind 8.74 m/s) 4.49 %/min par gayi —
matlab wahi mission shaant din mein ~30% zyada der udti. Pre-flight
planning mein wind forecast ko risk score mein sabse zyada weight (30/100)
isiliye diya hai.

## 2. Compliance engine injected galtiyaan pakadta hai
30 missions mein 5 FAIL: 1 mission 120 m ceiling ke upar (M018, 128.5 m),
1 geofence 500 m ke bahar (M014, 531 m), 2 landing 30% reserve ke neeche
(M022 15.7%, M026 26.7%), GPS drop wali mission mein minimum 5 satellites.
Har FAIL mission summary mein naam ke saath dikhta hai — operator ko
poora log kholna nahi padta.

## 3. Purani battery chup-chaap risk hai
BAT-03 (205 cycles): health 83.6%, average voltage sag 1.44 V — nayi
BAT-01 (0.64 V) se dugna se zyada. Sag ka matlab: load padte hi voltage
girta hai, drone ko lagta hai battery khatam, jabki charge bacha hota
hai — beech mission mein forced landing ka risk. Health flag RETIRE_SOON
isiliye: capacity se zyada sag asal warning hai.

## 4. Mission type ke hisaab se planning
Orbit inspection sabse lambi (avg 15.6 min, landing battery sabse kam),
corridor sabse chhoti (6.4 min). Efficiency best mapping mission mein
136 m per 1% battery; hover test mein distance zero hone se efficiency
metric bekaar hai — wahan drain %/min hi sahi metric hai. Metric mission
type ke hisaab se chunna padta hai, ek number sab par nahi chalta.

## 5. Signal distance ke saath predictably girta hai
Distance vs RC signal r = -0.97. Matlab signal strength se distance ka
andaaza lag sakta hai, aur ek threshold par automatic warning set ho
sakti hai VLOS limit se pehle.

## Aage kya (real log aane par)
- RPTO/DJI log ko same schema mein convert karke poora pipeline re-run —
  koi code change nahi chahiye.
- Power BI dashboard (model taiyaar hai, assembly baaki hai).
- Risk score ko real outcomes se calibrate karna.
