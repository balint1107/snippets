# Fizikai késleltetés és váltás mérési melléklete

Fizikai felvétel még nincs. A mellékelt eszközök az eredeti fejlesztésből, változtatás nélkül származnak. Nem telepítenek drivert, nem vezérlik a Monitor kapcsolatát és nem módosítják a Pi-t.

## Fájlok és függőségek

- `latency-target.html`: helyben megnyitható céloldal; fókuszált ablakban szóközre vagy elsődleges egérgomb-lenyomásra 200 ms-os fehér felület.
- `measure-latency.py`: Python 3, FFmpeg és FFprobe szükséges; nincs külön Python-csomagfüggőség. A CSV a standard kimenetre, az összesítés a hibakimenetre kerül. Nem nulla kilépési állapot jelzi a hibás vagy hiányos próbát.
- `synthetic-control.csv`, `synthetic-control-summary.txt`: új szintetikus kontroll eredménye. Két ismert 20 ms-os eltolás, 200 fps; nem fizikai mérés.
- `jegyzokonyv.csv`: üres mérési lap; az üres cellák nem nulla késleltetést jelentenek.

## Előkészület

A vevő felszabadítását előzetesen egyeztetni kell, független beviteli vagy távoli kezelési lehetőség biztosításával. Rögzíteni kell az induló kért és tényleges állapotot, a cél OS-t, a kijelzőt, a frissítési frekvenciát, a böngészőt, a videó eredeti képkockasebességét és a mérőterületeket. A programozó változatlan jelenlétét külön ellenőrzés igazolja. A Windows-próba újraindítást igénylő lépései külön engedélyhez kötöttek. A Mac importját működő, megfelelően jogosított builddel külön kell minősíteni.

## Váltási bemutató

Ubuntu: Release → ellenőrzött leválasztás → Connect → ellenőrzött import → valódi mozgás, kattintás és billentyű. A Monitor állapotkijelzése és az USB-eszköz megjelenése mellett a fizikai működést is dokumentálni kell. Egy második gépre váltás csak minősített második klienssel nevezhető teljesnek. A próba végén vissza kell állítani az egyeztetett induló állapotot.

## Késleltetés

1. A céloldalt meg kell nyitni, és biztosítani kell az ablak fókuszát. Készüljön legalább 50 közvetlen és 50 USB/IP próba ugyanazon hardverrel és kijelzőbeállításokkal.
2. Filmre kell venni egy képben a kapcsolást jelző LED-et és a kijelző foltját. Az elektromos jelző biztonságos, leválasztott kialakítása vagy kalibrált működtető szükséges. Ne köss ellenőrizetlen áramkört az egérbe. Az ujj mozgása hozzávetőleges jelölő, ezt az eredményben jelölni kell.
3. A két terület sötét állapotban induljon. A próbák között legalább egy másodperc teljen el. A mérőterületek lehetőleg azonos képsor közelében legyenek. Ellenőrizni kell, hogy a videó időbélyege a valódi felvételi időt adja meg.
4. A téglalapok az eredeti, elforgatás nélküli videó képpontjaiban értendők, nem fedhetik egymást. Be kell állítani a fényességküszöböket a 0–255 tartományon; megengedett küszöb: 1–255.

```sh
python3 measure-latency.py felvetel.mp4 \
  --source 110,300,12,12 --screen 950,300,24,24 \
  > meres.csv 2> osszesites.txt
```

A koordináták példák. Az alap párosítási ablak 250 ms; ha indokolt, `--window-ms` segítségével módosítható. Ezt a jegyzőkönyvben rögzíteni kell. Az ablakon kívüli válaszok hiánynak/többletnek minősülhetnek; az eszköz nem állapítja meg önállóan az okot. 240 fps-nél egy képkocka kb. 4,17 ms, nem 0,001 ms: a CSV három tizedesjegye nem fizikai pontosság.

A jelentés tartalmazza a találatok, hiányok és többletek számát, a mediánt, legközelebbi rang szerinti p95-öt és maximumot. A mérés tartalmazza az inputeszköz, USB, hálózat, OS, böngésző és kijelző együttes hatását. A hálózati RTT nem helyettesíti. A váltási idő külön vizsgálat: parancselfogadástól a fizikailag működő új célgépig; az óra és a kezdőpont meghatározását dokumentálni kell.
