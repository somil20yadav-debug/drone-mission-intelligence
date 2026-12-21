# Viva / Interview Q&A — Drone Mission Intelligence

Har jawab Somil apne shabdon mein bol sake, itna simple rakha hai.
Pehla sawal pakka aayega — uska jawab sabse important hai.

## Project par sawal

**Q: Ye data real hai ya banaya hua?**
Sach bolna: "Synthetic hai. Mere paas apna drone nahi hai aur personal
flight logs nahi hain. Maine physics-based generator banaya — LiPo
discharge, voltage sag, wind, GPS — seed fixed hai, data reproducible
hai. Pipeline isliye banaya taaki real DJI/RPTO log same schema mein
daalte hi chal jaye. Synthetic ko real kabhi claim nahi kiya."

**Q: Generator mein physics kya hai?**
Battery state-of-charge current draw se integrate hota hai. Current =
hover baseline + speed + climb + wind ka hissa. Voltage = open-circuit
curve minus I×R sag; purani battery ka internal resistance zyada, isliye
sag zyada. Wind random walk + gust events. GPS satellites aur signal
distance ke saath girte hain.

**Q: Risk score kaise kaam karta hai?**
0-100 score, 5 factor: wind 30, battery health 25, GPS 20, distance 15,
altitude 10. Har factor limit ke paas jaane par points deta hai.
25 se neeche LOW, 75 ke upar NO-GO. Weight meri pilot judgement hai —
wind sabse bada risk hai isliye sabse zyada weight.

**Q: Compliance limits kahan se aaye?**
120 m / 400 ft AGL general ceiling hai, VLOS matlab drone hamesha nazar
mein, 30% battery reserve RTH ke liye achhi practice hai. Ye engineering
check thresholds hain, legal advice nahi — real flight se pehle DGCA /
Digital Sky ke current rules check karne hote hain.

**Q: Sabse interesting finding?**
Wind vs battery drain correlation 0.73. Aur purani battery ka voltage
sag nayi se dugna — capacity se pehle sag warning deta hai.

**Q: Real log mile to kya change hoga?**
Sirf ek converter: DJI log ke columns ko mere schema se map karna.
Cleaning, SQL, risk, battery — sab waise ka waisa chalega. Isiliye
schema pehle design kiya, data baad mein.

## Drone internals (pilot knowledge proof)

**Q: ESC kya karta hai?**
Electronic Speed Controller. Flight controller se signal lekar har motor
ki speed control karta hai — battery ki DC ko motor ke liye 3-phase
pulses mein badalta hai. Quadcopter mein 4 ESC, har motor ka ek.

**Q: Flight controller ka kaam?**
Drone ka dimaag. IMU, GPS, barometer ke data ko padhkar har motor ki
speed hazaron baar per second adjust karta hai taaki drone stable rahe
aur pilot ke command par chale.

**Q: IMU mein kya hota hai?**
Gyroscope (rotation rate) + accelerometer (acceleration/tilt). Isi se
flight controller ko pata chalta hai drone kitna jhuka hai. GPS position
deta hai, IMU attitude — dono milkar stable flight hoti hai.

**Q: GPS ka role aur kamzori?**
Position hold, RTH, waypoint navigation GPS se hota hai. Kamzori:
buildings/trees ke paas signal block ya reflect (multipath) hota hai,
satellites girte hain, position drift karta hai. Isiliye mere project
mein GPS drop anomaly aur minimum-satellite check hai.

**Q: LiPo battery ki khaasiyat?**
Lithium Polymer: halki, zyada current de sakti hai. 4S matlab 4 cell
series mein — full 16.8 V, nominal 14.8 V. Zyada discharge (3.0 V/cell
se neeche) battery kharab karta hai, isliye reserve rakha jata hai.
Storage voltage ~3.8 V/cell. Puffed (phooli) battery kabhi use nahi.

**Q: Voltage sag kya hai?**
Load padne par voltage ka girna. V_loaded = V_open − I×R. Purani battery
ka R badh jata hai, to tez climb mein voltage itna gir sakta hai ki
drone low-battery samajh kar land kar de, jabki charge bacha tha.

**Q: Telemetry kya hota hai?**
Drone se ground station ko live data: position, altitude, speed, battery,
signal, mode. Mera project isi telemetry ko 1 Hz par analyse karta hai —
har second ek row.

**Q: RTH kab trigger hota hai?**
Return To Home: pilot manually, signal loss par, ya low battery par
automatic. Drone pehle safe altitude par chadhta hai, phir home point
(GPS se recorded takeoff point) par wapas aakar land karta hai.

**Q: VLOS kyun zaroori hai?**
Visual Line of Sight — pilot drone ko apni aankh se dekh sake. Doosre
aircraft, birds, obstacles se bachne ki zimmedari pilot ki hai; camera
feed se depth aur aas-paas ka pura andaaza nahi lagta.

**Q: Barometer vs GPS altitude?**
Barometer air pressure se relative height deta hai — takeoff point se
kitna upar (AGL andaaza), tez aur smooth. GPS altitude dheema aur noisy
hota hai. Flight controller dono ko fuse karta hai.
