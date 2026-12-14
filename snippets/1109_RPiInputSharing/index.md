---
layout: default
codename: RPiInputSharing
title: "Billentyűzet és egér megosztása Raspberry Pi segítségével, MI-támogatott fejlesztéssel"
tags: snippets mieset
authors: Béres Bálint
---

<style>
/* Hosszú inline azonosítók és fájlnevek tördelése a tanszéki sablonban. */
.main-content :not(pre) > code { overflow-wrap: anywhere; }
</style>

# Billentyűzet és egér megosztása Raspberry Pi segítségével, MI-támogatott fejlesztéssel

A feladat egy Raspberry Pi-hez csatlakoztatott billentyűzet és egér megosztása volt több otthoni számítógép között, helyi hálózaton keresztül. A kijelzők közvetlenül kapcsolódtak a számítógépekhez, a monitor bemenetének váltása külön művelet maradt. A fejlesztés a bemeneti eszközök továbbítására terjedt ki.

Az OpenAI Codex összevetette a megoldásokat, felmérte a meglévő Pi-t, elkészítette az USB/IP próbát és kialakította a Server Monitor vezérlését. A szerző előírta az eredeti USB-eszköz céloldali megjelenését, a három operációs rendszer figyelembevételét és a szerver újraindításának kizárását a Windows-próba során. Az eredmény egy telepített Ubuntu-pilot és egy videóalapú késleltetésmérő eszköz lett. A teljes Mac–Ubuntu–Windows váltás és a fizikai késleltetés mérése nem készült el. A cikk ezért az Ubuntu-pilot és a mérési módszer eredményeit mutatja be; a háromplatformos megosztás további fejlesztési cél.

Az esettanulmány a forrásbeszélgetésekre, a megvalósításra és olvasási célú élő ellenőrzésekre épül. A gépnevek, magáncímek és elérési útvonalak általánosítottak. A promptok szerkesztett, esetenként összevont parafrázisok; az ábrák a források alapján készített magyarázó rajzok, nem egy végrehajtott fizikai bemutató képkockái.

## Tanulságok

- **Az „egérmegosztás” nem elég pontos követelmény.** Más megoldás továbbít asztali beviteli eseményeket, más emulál egy általános billentyűzetet, és más importálja az eredeti USB-eszközt. A szerző követelménypontosítása meghatározta a műszaki megoldás kiválasztását.
- **A három támogatandó rendszer három külön elfogadási próbát jelent.** A Linuxon sikerült import nem bizonyította sem a Windows, sem a Mac működését. A Macen az eszközlista lekérése és az eszköz tényleges csatlakoztatása is külön eredmény lett.
- **A kért állapotot meg kell különböztetni az igazolt kapcsolattól.** A Monitor gombja csatlakozást kér; a háttérsegéd az importált eszköz ellenőrzésével jelzi, hogy ez valóban megtörtént-e.
- **A meglévő Pi másik feladata meghatározta a telepítést.** Ugyanezen a gépen NXP-programozó működött, ezért csak a Logitech vevőt lehetett megosztani. Az összes USB-eszköz automatikus exportja nem felelt meg.
- **A sikeres szoftverteszt nem fizikai késleltetésmérés.** A szintetikus videóból visszanyert 20 ms a kiértékelő ellenőrzése. A valódi kattintástól a kijelző fényváltozásáig tartó időhöz külön felvétel kell.

## Az eredmény használata

A telepített változatban a Server Monitor Services oldalán egy adminisztrátori panel csatlakoztathatja az Ubuntu rendszerhez a vevőt, illetve felszabadíthatja azt. A **Connect** tartós csatlakozási igényt állít be, a **Release** törli ezt az igényt és leválasztja az importált eszközt. A vevő felszabadítása önmagában még nem kapcsolja azt a Machez vagy egy másik géphez: ehhez ott is működő, ellenőrzött importáló kell.

A Logitech `046d:c534` azonosítójú vevő a Pi USB-A csatlakozójában marad. A Linux USB/IP kiszolgáló a vezetékes hálózaton elérhetővé teszi, az Ubuntu pedig egy virtuális USB-vezérlő mögött importálja. A HID, vagyis emberi beviteli eszközökhöz tartozó illesztőprogram a fogadó gépen kezeli a billentyűzet- és egérinterfészeket. A [Linux protokollleírása](https://www.kernel.org/doc/html/latest/usb/usbip_protocol.html) szerint a kiszolgáló exportálja, a kliens importálja az eszközt; ez felel meg az eredeti USB-eszköz továbbítására vonatkozó igénynek.

![A rendszer eszközei és két külön útvonala](images/01-rendszer.png)

*1. ábra. Az igazolt adatút a vevő, a Pi és az Ubuntu között halad. A Monitor külön vezérlési útvonalon kér állapotot vagy csatlakozást. A Mac és a Windows a tervezett bővítés része; a képernyők közvetlen videókapcsolata ettől független.*

A kliens rendszerindítás után háttérszolgáltatásként is csatlakozhat, de ennek bejelentkezési képernyőn és hidegindítás után történő ellenőrzése elmaradt. A PC-n futó USB/IP kliens UEFI-ben, a GRUB rendszerindító menüben vagy az operációs rendszer előtti lemezfeloldásnál nem fut. Ezekhez a szakaszokhoz a célgép mellett külön, fizikai USB-kimenetet adó híd lenne szükséges. Ez a bővítés terv maradt.

A mellékelt [mérési útmutató](measurement/README.md), [böngészős céloldal](measurement/latency-target.html), [videóelemző](measurement/measure-latency.py) és [üres jegyzőkönyv](measurement/jegyzokonyv.csv) a fizikai próba előkészítéséhez használható. A céloldalt megnyitva szóközre vagy kattintásra fehér mérőfolt jelenik meg. A videó kiértékeléséhez Python 3, FFmpeg és FFprobe kell.

A [szintetikus kontroll CSV-je](measurement/synthetic-control.csv) és [összesítése](measurement/synthetic-control-summary.txt) két illesztett, 20 ms-os választ, nulla hiányt és nulla többletet mutat. Ezekkel az elemző elvárt kimenete áttekinthető. Az Ubuntu-pilotban a hálózati import és a Monitor vezérlése igazolt; a tényleges egérmozgás, kattintás, gépváltás és fizikai késleltetés még elfogadási próbát igényel.

## A munkafolyamat tanulságos részletei

### A PiKVM-kérdésből pontos USB-követelmény lett

A kiinduló beszélgetésben PiKVM és játék közbeni késleltetés szerepelt. Ez könnyen a videót is továbbító távoli konzolok felé vitte a választ. A szerző először a billentyűzet és az egér megosztására korlátozta a feladatot, a kijelző forrásának váltása külön művelet maradt. A további pontosítás az eredeti távoli USB-eszköz helyi megjelenését írta elő.

```text
A Pi-hez csatlakoztatott vevőt a helyi hálózaton továbbítsd.
A célgép az eredeti USB-eszközt lássa, mintha helyben csatlakozna.
Mac, Ubuntu és Windows 11 is szerepeljen a vizsgálatban.
GitHubon elérhető megoldásokat is keress, és mérd fel a korlátaikat.
```

A [Deskflow](https://github.com/deskflow/deskflow) és az Input Leap az asztali bevitel megosztására szolgáló irány volt. Az eredeti USB-eszköz importálásához viszont USB/IP került előtérbe. A Codex közben PiKVM USB-emulációt és VirtualHere-t is javasolt. A közvetlen USB-kábelt igénylő PiKVM-javaslat után a szerző ismét jelezte, hogy a továbbításnak a hálózaton kell történnie. Ez konkrét emberi korrekció volt: a részben megfelelő ajánlásból nem következett a teljes követelmény teljesítése.

| Megközelítés | Mit kap a célgép? | Szerepe ebben a munkában |
|---|---|---|
| Deskflow / Input Leap | Beviteli eseményeket egy futó rendszerben | Vizsgált alternatíva; nem az eredeti USB-vevő importja |
| USB/IP | Az exportált USB-eszközt virtuális vezérlőn | A telepített Linux-pilot alapja |
| PiKVM USB-emuláció | Emulált billentyűzetet és egeret fizikai USB-kapcsolaton | Felmerült irány; nem ezt telepítették |
| VirtualHere | Saját USB-továbbítási rendszerének kliensoldali eszközét | Többplatformos jelöltként szerepelt, helyi minősítése nem történt meg |

A beszélgetésben említett általános késleltetésbecslések becslésként szerepelnek. A tényleges eszköz, kijelző, alkalmazás és kapcsolati út együtt határozza meg a tapasztalható választ.

### A Pi felmérése és a programozó megőrzése

A választott Raspberry Pi 4B Ubuntu Server rendszere eredetileg NXP-programozáshoz készült. A hozzá tartozó előzménybeszélgetésből kiderült, hogyan lett elérhető és milyen programozó csatlakozik hozzá. Az USB-megosztás feladata nem adott felhatalmazást a programozó exportálására vagy a firmware újraírására.

A Codex a Logitech vevőt és a külön FTDI soros programozót azonosította. A vevő billentyűzet- és egérinterfészeket hirdetett; a leírókban 8 ms-os, illetve 2 ms-os lekérdezési intervallum szerepelt. Ezek USB-leíróértékek, nem a teljes út mért késleltetései. A vevő teljes sebességű USB-eszközként jelent meg; a 12 Mbit/s megjelölés szintén USB-kapcsolati jellemző.

Az első Linux-próba ugyanazon a Pi-n exportálta és importálta a vevőt, elkülönített hálózati névtérben. Ez azt igazolta, hogy a hardver és a Linux USB/IP út együtt képes az eredeti azonosító és az egérinterfész megjelenítésére. Nem igazolta még a két gép közötti hálózati használatot. A próba visszaállította a vevő helyi illesztőprogramját, és ellenőrizte a programozó soros eszközének megmaradását.

### A tervből Ubuntu-pilot lett

A szerző a végrehajtás előtt telepítési tervet és az eszközök közötti kapcsolatokat bemutató ábrát kért. A Codex Linux USB/IP exportálót javasolt a Pi-re, Linux-klienst az Ubuntura, külön importálót a Windowsra és forrásból vizsgálandó klienst a Macre. A Monitor feladata a kiválasztás és az állapot ellenőrzése lett; a folyamatos USB-forgalom nem a webalkalmazáson keresztül halad.

```text
Valósítsd meg a tervezett telepítést és végponti ellenőrzéseket,
de Windows 11-próba nélkül: a szervert most nem lehet újraindítani.
Őrizd meg a Pi programozófunkcióját és a futó Ubuntu rendszert.
```

A Pi szolgáltatása csak az ellenőrzött vevőt exportálja. Saját tűzfalszabály korlátozza az USB/IP elérését a kijelölt kliensre. Az Ubuntu háttérsegédje tartósan megjegyzi, hogy kértek-e csatlakozást; egy időzítő tíz másodpercenként újra megpróbálja azt, amíg az igény fennáll. Ez az időzítési periódus az újrapróbálkozás üteme, nem ígéret tíz másodperces helyreállításra.

A Monitor adminisztrátori jogosultságot ellenőriz, és rögzített SSH-segéden keresztül csak az állapot, csatlakoztatás és leválasztás műveletet hívhatja. A külön kulcs és a rögzített kiszolgálóazonosság határolja a vezérlést. A hálózati USB-elérést ettől külön tűzfalszabály védi; a webes bejelentkezés önmagában nem védi az USB-adatkapcsolatot.

![Kért és ellenőrzött állapot megkülönböztetése](images/02-allapotok.png)

*2. ábra. A forráskód szerinti állapotok magyarázata. A várakozás, az igazolt import és az ellenőrizhetetlen kapcsolat külön jelentést kap. A rajz nem a Monitor képernyőképe.*

A két külön gép közötti próbában az Ubuntu importálta az eredeti Logitech-azonosítót, és létrejött az egér beviteli eseményeszköze. Az autentikált Monitor Connect és Release művelete is működött. A Pi exportálójának újraindítása után az Ubuntu időzítője újra csatlakoztatta a vevőt. A szerver rendszerindítási azonosítója nem változott, és a programozó soros eszköze megmaradt.

Ez a működő alap egyelőre egyetlen minősített célgépet kezelt. A több operációs rendszer között biztonságosan átadó, minden kliensen igazolt teljes választó továbbra is bővítési feladat volt.

### A Macen a lista már működött, az import még nem

A Machez a Codex először megvizsgálta az upstream buildet, majd a szerző kérésére a GitHub-forrásból készített parancssori klienst. A szerző az alkalmazástelepítést kizárta. A forrásból épített kliens öt könyvtártesztje sikerült, és ideiglenes hálózati engedély mellett lekérte a Pi eszközlistáját.

Az import másik rendszerjogosultságot igényelt. A macOS elutasította a virtuális USB-vezérlő létrehozását. A [kliens dokumentációja](https://github.com/karstx/usbip-macos#permissions) szerint bekapcsolt SIP mellett Apple által engedélyezett USB host-controller jogosultsággal aláírt és megfelelő profillal ellátott alkalmazáscsomag kell. A SIP a macOS rendszerintegritás-védelme; a rendszergazdai futtatás önmagában nem helyettesíti ezt az engedélyt.

```text
Ne telepíts külön alkalmazást; a GitHub-forrásból dolgozz.
Vizsgáld meg, hogy a szükséges lépést el lehet-e végezni sudo-val.
```

Ez a pontosítás a csomagolási választást érintette, a platform jogosultsági feltételét nem szüntette meg. A történeti próbában a SIP bekapcsolva maradt, az ideiglenes Mac-hozzáférést visszavonták. A Mac céloldali működése és a Windows-kompatibilitás további minősítést igényel.

### A késleltetésmérő külön bizonyítási láncot kapott

A Codex két részből álló eszközt készített. A böngészőben megnyitható céloldal szóközre vagy elsődleges egérgomb-lenyomásra 200 ms-ra fehérré válik. A videóelemző egy nagy képkockasebességű felvétel két kijelölt területének fényességét vizsgálja: az egyik az inputot jelző fény, a másik a kijelző válasza.

A kiértékelő az első sötétből világosba váltásokat párosítja, és az időbélyegek különbségéből ad késleltetést. Hiányzó válaszokat és többletvillanásokat is jelez. Az elemzés az átlag mellett a hibás vagy hiányos próbasorozatokat is jelzi.

![A fizikai mérés összeállítása](images/03-meres.png)

*3. ábra. Tervezett fizikai mérés: egy kameraképben az elektromos kapcsolást jelző fény és a kijelző válasza. A rajz mérési elrendezést szemléltet; nem készült hozzá valódi mérési videó.*

A történeti ellenőrzés egy 200 fps-es, mesterséges videó két ismert 20 ms-os eltolását találta meg. A publikáció előkészítésekor külön generált kontrollvideóval is megismételték az ellenőrzést. A vizsgálat a szűk párosítási ablak és az egymást fedő mérőterületek hibajelzésére is kiterjedt. Ezek a szoftver működését támasztják alá, nem adnak számot a valódi egér válaszidejére.

## Ellenőrzött eredmények és nyitott feladatok

| Terület | Fejlesztési próba bizonyítéka | Utólagos ellenőrzés / korlát |
|---|---|---|
| Pi és vevő | Sikeres helyi export/import és visszaállítás | Exportáló aktív; Logitech vevő és külön programozó jelen van |
| Ubuntu hálózati import | Eredeti USB-azonosító és egér eseményeszköz | A dedikált állapotsegéd kért és igazolt csatlakozást jelzett; az USB-lista és a Pi kapcsolata összhangban volt |
| Monitor | Hitelesített Connect/Release, anonim és érvénytelen művelet elutasítása | Vezérlők forrása átnézve; a szerző kérésére új állapotváltás nem történt |
| Újracsatlakozás | Exportáló szolgáltatás újraindítása utáni helyreállás | Időzítő aktív; új megszakítási próba nem történt |
| Mac | Lista lekérhető; virtuális vezérlő létrehozása elutasítva | Továbbra is történeti blokkolásként szerepel; új aláírt klienspróba nem volt |
| Windows / rendszerindítás | A Windows-próba kifejezetten kimaradt | Hidegindítás, bejelentkezési képernyő és UEFI-használat nincs igazolva |
| Mérések | Szintetikus videó két 20 ms-os eltolása visszanyerhető | Új szintetikus kontroll sikerült; fizikai késleltetés és váltási idő nincs mérve |

A történeti fejlesztési ellenőrzésekben 27 Monitor Python-teszt, a Go tesztcsomag és az éles frontend build sikerült. A frontend típusellenőrzése egy már meglévő `async_hooks` hibát továbbra is jelzett. Ezek külön ellenőrzések, nem egy minden hibától mentes teljes rendszer minősítése. Az utólagos vizsgálatban a működő szolgáltatások olvasási ellenőrzése és a mérési melléklet kontrollja történt; az összes alkalmazásteszt ismételt futtatása elmaradt.

Az élő Ubuntu-lekérdezésben a sima `usbip port` parancs helyi nyilvántartási olvasási figyelmeztetést adott. A dedikált, emelt jogosultsággal futó állapotsegéd viszont igazolta az importot, a Logitech-azonosító szerepelt az USB-listában, a Pi pedig aktív klienskapcsolatot mutatott. A figyelmeztetés mellett az eltérő források együttes értékelése lehetővé tette az import állapotának ellenőrzését. Fizikai egérmozgást ezek sem bizonyítanak.

A felülvizsgált megvalósítási dokumentációban továbbra is a Linux USB/IP-import az igazolt út. Az UpSnap `59f60ce` és az infrastruktúra `fe7daa1` forrásállapotának ellenőrzése nem adott új fizikai használati vagy késleltetési eredményt. A pilot teljes használati elfogadásához valódi gépelési és egérpróba, megszakítás utáni helyreállás és azonos körülmények között végzett közvetlen USB–USB/IP összehasonlítás szükséges. A Windows-, macOS-, bejelentkezési és rendszerindítási próbák külön érvényességi kört jelentenek.

## A még hiányzó fizikai próba menete

A fizikai elfogadási próba előkészítése elkészült. Az alábbi eljárás a még végrehajtandó mérés menete.

1. Legyen egy független kezelési lehetőség, és ellenőrizzük, hogy a vevőt senki nem használja. Jegyezzük fel az induló csatlakozási igényt és a tényleges tulajdonost. A programozó eszközt ne exportáljuk.
2. Ubuntun a Monitorban válasszuk a Release, majd a Connect műveletet. Mindkét végállapotot ellenőrizzük. Az import után valódi egérmozgást, kattintást és billentyűleütést is próbáljunk ki. Ez egy célgép felszabadítási és visszacsatolási bemutatója; teljes kétgépes váltás csak egy második minősített klienssel állítható.
3. A késleltetéshez nyissuk meg a mellékelt `latency-target.html` oldalt a célgépen, és adjunk neki fókuszt. A kijelző fehérre váltása a mérendő válasz, nem a JavaScript eseménykezelőjének időbélyege.
4. Vegyük fel egy képen a kijelző mérőfoltját és az elektromos kapcsolást jelző, biztonságosan leválasztott LED-et vagy kalibrált működtetőt. Az ujj mozgása csak közelítő kiindulópont. A két terület lehetőleg ugyanazon kameraképsor közelében legyen. A felvétel sötét mérőterületekkel induljon, a próbák között legalább egy másodperc teljen el.
5. Ugyanazzal a vevővel, kijelzővel, képfrissítéssel, mérőfolttal és kamerabeállítással készüljön legalább 50 közvetlen USB-s és 50 hálózati próba. A közvetlen bekötés idejére a vevőt csak egyeztetett, szabad állapotban mozgassuk át.
6. Az eredeti, valós idejű videó időbélyegeit használjuk. A lassított export átírhatja az időskálát. A 240 fps-es felvétel egy képkockája körülbelül 4,17 ms; az expozíció, a kamera soronkénti kiolvasása és a küszöbválasztás további bizonytalanságot okoz.

A két téglalapot az eredeti videó képpontjaiban kell megadni; az alábbi koordináták pusztán példák:

```sh
python3 measure-latency.py felvetel.mp4 \
  --source 110,300,12,12 --screen 950,300,24,24 \
  > meres.csv 2> osszesites.txt
```

A jelentésben szerepeljen a sikeres, hiányzó és többletválaszok száma, a medián, a p95 és a maximum. A p95 alatt a sikeres minták legalább 95%-a található. Hibát jelző futásnál a hiányzó válaszokat nem szabad az eredményből észrevétlenül kihagyni. A közvetlen és hálózati eloszlás különbsége a konfiguráció teljes többlethatását jellemzi; nem izolálja a hálózati átvitelt minden más tényezőtől.

A gazdagépváltás idejét külön mérjük: a parancs elfogadásától az új gazdagépen igazolt és fizikailag használható bemenetig. Ezt nem szabad összekeverni a már fennálló kapcsolat kattintási késleltetésével. A [mérési melléklet](measurement/README.md) az eszközöket, a függőségeket és a kitöltendő jegyzőkönyvet együtt tartalmazza.

## A szerző döntései és az MI feladatai

| Szerzői döntés | A Codex munkája | Következmény |
|---|---|---|
| A videó és az asztali munkamenet továbbításának kizárása, az eredeti USB-eszköz előírása | Alternatívák kutatása és USB/IP próba | A megoldás a tényleges eszközkövetelményhez igazodott |
| A LAN-átvitel és a három célrendszer rögzítése | Pi, Linux-, Mac- és Windows-klienslehetőségek összevetése | A közvetlen USB-emuláció nem lett kész hálózati megoldásként bemutatva |
| Telepítési terv és kapcsolati ábra kérése | Szerepek, vezérlési út és telepítési lépések kidolgozása | Ellenőrizhető lett, melyik gépnek milyen feladata van |
| A szerver újraindításának kizárása a Windows-próba során | Ubuntu-pilot, Monitor-integráció, helyreállási próba | Használható részmegoldás készült, a Windows eredményét nyitva hagyva |
| Forrásból használható Mac-kliens és a sudo-jogosultság vizsgálatának kérése | Build, tesztek, lista- és importpróba, jogosultsági elemzés | Elkülönült a futtatható kliens és a rendszer által engedélyezett import |
| A publikáció előkészítésének olvasási vizsgálatra korlátozása | Állapotellenőrzés, kontrollvideó, mérési csomag | Az aktív kapcsolat megmaradt; a fizikai mérés nem kapott kitalált eredményt |

A Codex értéke itt az volt, hogy a megoldáskereséstől eljutott a telepíthető szolgáltatásokig, a vezérlésig és az ellenőrzéshez szükséges eszközökig. A felhasználói pontosítások közben többször módosították a műszaki irányt és az elfogadási feltételeket. A dokumentált eredmény egy működő Linux-alap és egy előkészített mérési eljárás; játékra való alkalmasságot, többplatformos kész megoldást vagy számszerű időmegtakarítást ez a munka nem bizonyított.

## Források és anonimizálás

- A „PiKVM Gaming Latency”, az „Evaluate Input Leap for server-local” és a „Prepare RPi 4B NXP flasher image” forrásbeszélgetés; a fejlesztési próbák és az utólagos olvasási vizsgálat. A pontos belső bizonyítékútvonalakat a privát munkajegyzet őrzi.
- A megvalósítás `docs/usb-input-tunnel.md` és `docs/dashboard-ui.md` dokumentációja; az exportáló, az Ubuntu-segéd, a Monitor API és a felületi komponens forrása. A korai tervezési bekezdések értelmezésének alapja a későbbi telepítési leírás és a forráskód volt.
- [Linux USB/IP protokoll](https://www.kernel.org/doc/html/latest/usb/usbip_protocol.html) és [Deskflow](https://github.com/deskflow/deskflow): a megoldások eltérő absztrakciós szintje.
- [usbip-macos jogosultságok](https://github.com/karstx/usbip-macos#permissions): a bekapcsolt SIP melletti import feltétele. Ez nem helyettesíti a konkrét build és gép újrapróbálását.
- Szerkezeti minták: a korábbi Service Monitor, Accounting Service és NanoPyx esettanulmány tényleges szövege. A tanulságok, a használat, a konkrét promptok, a saját döntések és az ellenőrzési korlátok bemutatása adta a szerkezeti mintát.
- A magántelepítés címei, kulcsai, felhasználónevei és a programozó egyedi azonosítói nem részei a publikálható csomagnak. A Logitech termékazonosító a műszaki reprodukálhatóságot szolgálja.
