---
layout: default
codename: NodeCoordinatorTests
title: "Beágyazott vezeték nélküli rendszer tesztelése MI segítségével"
tags: snippets mieset
authors: Béres Bálint
---

<style>
/* Hosszú inline azonosítók és fájlnevek tördelése a tanszéki sablonban. */
.main-content :not(pre) > code { overflow-wrap: anywhere; }
</style>

# Beágyazott vezeték nélküli rendszer tesztelése MI segítségével

A feladat egy node és több coordinator közötti rádiós kommunikáció ellenőrzése volt. A vizsgálatnak ki kellett terjednie a soros parancsválaszokra, a csomagok célba érésére és továbbítására, valamint az elvesző vagy hibás nyugták kezelésére.

Az OpenAI Codex a tesztkeretrendszer továbbfejlesztését, a firmware és a tesztvezérlő hibáinak feltárását, valamint a futások kiértékelését végezte. A szerző határozta meg az elvárt működést, kérte a valós eszközös ellenőrzést, és azonosította a tesztből hiányzó felhasználási helyzetet. A fő munkaszakasz után külön visszaellenőrzés mutatta meg a megoldás korlátait. Az újabb kulcs- és csoportszinkron-változat ezt követően külön fizikai és natív minősítést kapott.

A tanulmány szerepneveket használ: node, coordinator, host test runner és emulált gateway. A vállalati és terméknevek, eredeti projektnevek, címek, eszközazonosítók és belső hivatkozások anonimizáltak. A promptok szerkesztett, anonimizált parafrázisok. Az ábrák forrásokból újrarajzolt szemléltetések; nem képernyőképek és nem független rádiós mérések.

| Ellenőrzött eredmény | Amit az adott futás igazolt |
| --- | --- |
| 42/42 coordinator- és 34/34 rendszerteszt | A soros javításokhoz tartozó történeti firmware-pár és kiválasztott tesztpad működése. |
| 1280/1280 kérés-válasz | 20 CTS-t betartó soros terhelési profil, hibás vagy hiányzó válasz nélkül. |
| 38/38 rendszerteszt | Későbbi bővített profil, önálló hálózatfelismeréssel és tartós mentés ellenőrzésével. |
| 35 siker, 3 hiba | Az R5 teljes futása sikertelen; eredménye a későbbi sikerek mellett is megmarad. |
| 28/28 fizikai rendszerteszt, 124/124 natív teszt | Az R6 újabb kulcs- és csoportszinkron-változatának minősítése, elkülönített eszközpáron. |

A teszteredmények értelmezéséhez rögzíteni kell az előre beállított állapotot, a megfigyelési pontot és a vizsgált firmware-változatot.

## Tanulságok

- **Az elfogadási feltételt a használati helyzetből kell levezetni.** Az előre beállított hálózati azonosítóval sikeres rádiós teszt kihagyta az új node önálló hálózatfelismerését. A szerző visszajelzése alapján új indulóállapot és külön próba került az elfogadási feltételek közé.
- **A megfigyelési pont határozza meg, mit lehet állítani.** A soros capture, a rádiós számláló és a végállapot együtt mutatja meg a csomag útját. A capture-ben látható csomagszám a host soros megfigyelése.
- **A terhelés feltétele a működési szerződés része.** A CTS-t betartó 1280 kérés-válasz sikere az előírt küldési módra érvényes. A túl nagy bursttel küldött negatív kontroll más vizsgálat.
- **A későbbi hibás futásnak is helye van az eredményben.** R5 teljes profilja 35 sikerrel és 3 hibával zárult. A célzott siker és a takarítás eredménye mellett ezt is meg kell őrizni.

## Az eredmény használata

A mellékelt [futásösszesítő JSON](data/ellenorzott-eredmenyek.json) semleges R1–R6 azonosítókkal kapcsolja össze az esetek eredményét, a takarítást és a soros capture adatait. A tanulmányhoz tartozó könyvtárból Python 3-mal olvasható ki a három különböző teljes rendszerprofil.

```sh
python3 - <<'PY'
import json

with open("data/ellenorzott-eredmenyek.json", encoding="utf-8") as source:
    runs = json.load(source)["runs"]
for name in ("R4-system", "R5-resident", "R6-system"):
    counts = runs[name]["counts"]
    print(f'{name}: {counts.get("passed", 0)} siker, {counts.get("error", 0)} hiba')
PY
```

R4 eredménye **38 siker és 0 hiba**, R5-é **35 siker és 3 hiba**, R6-é **28 siker és 0 hiba**. A három profil eltérő firmware-állapotot és tesztkatalógust vizsgált. A [bizonyítékjegyzék](data/forrasjegyzek.md) megadja az olvasásukhoz szükséges határokat.

A saját tesztpadon először a firmware-változatot, az eszközszerepeket, az indulóállapotot és a helyreállítás menetét kell rögzíteni. Egy esethez ezután az ingert, az elvárt állapotot és a megfigyelési pontot kell kijelölni. A következő történetek megmutatják, milyen hibát fed fel ez a felbontás.

## A munkafolyamat tanulságos részletei

### A tesztpad: külön vezetékes és rádiós út

A központi vizsgálatokban egy fizikai node és két fizikai coordinator vett részt. Mindhárom eszköz soros adapteren keresztül csatlakozott a tesztet futtató számítógéphez. A node és a coordinatorok között valódi RF-forgalom zajlott; a coordinatorok egymás közötti szinkronizációja és a másodlagos szerep kalibrációja is része volt a rendszerpróbáknak.

![1. ábra. A fő eredményfutások dokumentált fizikai tesztpadjának blokkvázlata. A két coordinator nem minden esetben aktív egyszerre: a tesztek külön-külön is kijelölik az egyetlen rádiós partnert.](images/01-tesztelrendezes.svg)

*1. ábra. A fő eredményfutások dokumentált fizikai tesztpadjának blokkvázlata. A két coordinator nem minden esetben aktív egyszerre: a tesztek külön-külön is kijelölik az egyetlen rádiós partnert.*

A számítógép egyúttal az upstream gateway UART-oldali viselkedését is emulálta: paramétereket és életjeleket küldött, illetve fogadta a továbbított adatokat. Fizikai gateway nem szerepelt ezekben a minősítő futásokban. A kapcsolatok rajza nem állít semmit az adapterek belső huzalozásáról vagy a tápegységek kialakításáról.

A soros kapcsolat egyszerre szolgált tesztvezérlésre és megfigyelésre. A node esetén állapotképek, rádiós számlálók és korlátozott tesztműveletek voltak elérhetők. A coordinator UART-ja a gateway felé menő valódi protokollforgalmat is hordozta. Ezért egy UART-hiba a tesztrendszer láthatóságát és az adatátvitelt is befolyásolhatta.

A történeti kiválasztott padból egy további coordinator kimaradt a felhasználó döntése alapján, miután rádiós hibákat jelzett. A két megfelelőnek talált példány eredménye nem terjeszthető ki erre a harmadik eszközre. A hiba hardveres, időzítési vagy környezeti oka nem nyert bizonyítást.

### Az automatizált rendszerpróba felépítése

> Futtasd le az eszköz- és rendszerteszteket valódi node és coordinatorok között. Ne csak a parancsválaszokat ellenőrizd: legyen bizonyíték a rádiós továbbításra, a nyugtázásra és a helyreállásra is.

A keretrendszer Go nyelvű tesztfuttatót, közös soros eszközkezelést és firmware-be épített, korlátozott tesztvezérlést használt. A tesztesetek deklarálták az eszközigényt, a határidőt, az elvárt megfigyeléseket és a takarítást. A rendszer a tervből futtatható esetpéldányokat állított elő: ugyanaz a viselkedés több coordinatorral külön ellenőrzést kapott.

| Réteg | Mi futott ténylegesen? | Mire adott bizonyítékot? |
| --- | --- | --- |
| Natív host teszt | Az eredeti C források számítógépen, hardverhelyettesítőkkel és ASan/UBSan ellenőrzéssel. | Memóriakezelés, formátumok, állapotmenetek; fizikai RF nélkül. |
| Resident eszközteszt | Tesztvezérléssel ellátott firmware valódi áramkörön. | UART-protokoll, paraméterkezelés és eszközviselkedés. |
| Koordinált rendszerpróba | Valódi node és coordinatorok, számítógépes gateway-emulációval. | RF-kapcsolat, továbbítás, ACK, újraküldés és több eszköz együttműködése. |

Egy futás először ellenőrizte az eszközök személyazonosságát, firmware-változatát és képességeit. Ezután létrehozta a szükséges állapotot, végrehajtotta az ingert, és konkrét feltételekre várt. Ilyen feltétel volt a természetes JOIN megjelenése, a megfelelő sorszámú ACK vagy az ürült küldési sor. A teszt nem attól lett sikeres, hogy egy parancs hiba nélkül lefutott.

A soros olvasók az összes résztvevőn aktívak maradtak. A rendszer korlátozta a párhuzamos hozzáférést, és az egyes parancsok idejére összehangolta az automatikus életjelküldést. Egy teszteset nem kapott hallgatólagos újrafuttatást a kedvező eredmény eléréséig; a rádiós protokoll saját újraküldése ettől külön vizsgált működés volt.

A futásokhoz JSON- és HTML-jelentés, eseménynapló, nyers soros adatrészletek, tesztterv és helyreállítási jegyzék tartozott. A hibás előkészítés blokkolhatta a függő teszteket, a hibás takarítás pedig kizárhatta a közös tesztpad további használatát. A végső takarítás külön határidővel próbálta meg rendezni az érintett eszközöket.

### Egy elvesző ACK bizonyítása

A nyugta, azaz ACK azt jelzi, hogy a fogadó elfogadta a hozzá tartozó csomagot. Ha a nyugta elvész, az adó ismétel. Ettől még a gateway felé nem szabad többször kézbesíteni ugyanazt az alkalmazási eseményt. Ezt a két jelenséget külön megfigyelésekkel kellett igazolni.

![2. ábra. Fogalmi csomagsorrend a két ACK eldobását vizsgáló esethez. A k jelölés kitalált sorszám; a sorok sorrendet mutatnak, időskálát és mért késleltetést nem.](images/02-csomagcsere.svg)

*2. ábra. Fogalmi csomagsorrend a két ACK eldobását vizsgáló esethez. A k jelölés kitalált sorszám; a sorok sorrendet mutatnak, időskálát és mért késleltetést nem.*

A teszt először két véges ACK-hibát állított be a coordinatoron, majd szoftveres eseményt indított a node-on. A payload ezután a termelési csomagkészítőn, rádiós küldésen és fogadáson keresztül jutott a coordinatorhoz. Az injektált eseményindítás nem igazolta a fizikai érzékelő vagy kontaktus működését.

| Automatikus feltétel | Megfigyelési pont |
| --- | --- |
| Pontosan két hibainjektálás, legalább három RF-küldés és három ACK-kísérlet. | Firmware-számlálók a rádiós és ACK-határon. |
| Pontosan egy UART-továbbítás, változatlan alkalmazási payload. | A coordinator rögzített soros kimenete. |
| A végső ACK sorszáma egyezik, a node küldési sora kiürül. | A node validált ACK-számlálója és állapotképe. |

A hibás CRC-jű és téves sorszámú ACK-k külön eseteket kaptak. A másik irányú unicast-próbák a címzett elkülönítését, a visszanyugtát és az ismétlés kezelését is vizsgálták. Az egyetlen UART-példány önmagában nem bizonyítaná a rádiós ismétléseket: azokat a firmware számlálói tették megfigyelhetővé.

### Amikor a rádiózás betöltötte a soros puffert

> A coordinator rádiózás és kalibráció közben túlcsorduló UART-vételét terheléses teszttel diagnosztizáld. Javítsd a kommunikációt, és a rendszer működését is ellenőrizd újra.

A hiba terhelésfüggő volt. Az eredeti 255 bájtos körpuffer mellett egy rögzített, aktív rádiós alapprofil 64 maximális kéréséből csak 62-re érkezett válasz. A nagyobb, több keretet egyszerre küldő próbák szintén kimerítették a vételi kapacitást. A jelzett hiba a nyers fogadópuffer betelésére utalt; a válaszok CRC-hibája nem jelentkezett.

A javítás 512 bájtos fogadópuffert és a szabad helyet is figyelembe vevő CTS-vezérlést vezetett be. A CTS a küldőnek jelzi, mikor fogadható új keret. A fogadó teljes maximális keretre és a hardveres FIFO-ra tartalékolt helyet; a host egy megkezdett keretet befejezett, majd a következő előtt újra ellenőrizte a jelzést. Ezzel elkerülhetővé vált a félbehagyott keret és a következő üzenet összecsúszása.

Kalibráció alatt a passzív rádióvétel mellett a megszakításos UART-pufferelés működhetett, a parancs végrehajtása viszont megvárta a rádiós művelet lezárását. A munka nem egyszerű puffernövelés volt: a vételi kapacitást, az RF-foglaltságot, a CTS-szint értelmezését és a host keretkezelését együtt kellett rendezni.

![3. ábra. A végső soros terhelésvizsgálat négy fázisa. Minden fázis öt, egyenként 64 kéréses profilt tartalmazott. Forrás: R1 terhelési összesítő.](images/03-terheles-eredmeny.svg)

*3. ábra. A végső soros terhelésvizsgálat négy fázisa. Minden fázis öt, egyenként 64 kéréses profilt tartalmazott. Forrás: R1 terhelési összesítő.*

A nagyobb puffernek költsége is volt: a dokumentált resident image 336 bájttal több RAM-területet foglalt. A linker által jelzett szabad allokációs rés 1188-ról 852 bájtra csökkent; ez nem futás közben mért szabad heap. A végső, 64 rövid kérést küldő A-kalibrációs profil 4,65 másodpercig tartott a két másodperces lecsengési várakozással együtt, ezért ez nem vezetékszintű átviteli sebesség.

A 20 támogatott profilban 1280/1280 válasz érkezett, hiányzó vagy duplikált válasz, parserhiba és hibás CRC nélkül. A csak a teljes sorozat előtt CTS-t ellenőrző, nagy keretcsomagok szándékos negatív kontrollok voltak; ezekre nem állítható veszteségmentes működés. A kalibrációs fázist minden válasz RF-állapotjelzője alátámasztotta. Egy korábbi, tévesen kalibrációnak nevezett futást kizártak, mert a beállított prioritás nem eredményezett valódi kalibrációt.

### A sikeres teszt is kihagyhat egy fontos működést

A kommunikációs tesztek eleinte közvetlenül beállított hálózati azonosítóval dolgoztak. Így ellenőrizték a rádiós kapcsolatot, de nem azt, hogy az új node önállóan megtalálja és kiválassza a hálózatot. A szerző azonosította ezt a hiányt, és kérte a korábbi megvalósítás összevetését az aktuális ággal.

> A node-nak rádió alapján kell megtanulnia a hálózati azonosítót. Nézd meg a korábbi megvalósítást, állítsd helyre ezt a működést, és készíts hozzá külön rendszerteszteket.

Az összehasonlítás megmutatta, hogy a korábbi hálózatfelismerési megoldás nem került át az aktuális fejlesztési vonalba. Az MI előző magyarázata a hiányzó működést tévesen szándékosnak tekintette. A tesztek ugyanezt a feltételezést rögzítették: az azonosítót előre megadták, az azonosító nélküli rádiós tiltást pedig elvárt viselkedésként ellenőrizték.

Az új elfogadási feltétel szerint a node ismeretlen hálózattal és törölt kalibrációval indult. Valódi presence csomagokból kellett választania, kalibrálnia, természetes JOIN-t küldenie, majd újraindítás után visszaállítania ugyanazt az azonosítót és frekvenciaeltolást. A külön tesztek a hiányzó jelenlétet, az idegen hálózatot és a korábbról megmaradt, hálózathoz nem kötött frekvenciaadatot is ellenőrizték.

| Futás | Eredmény és jelentés |
| --- | --- |
| R3a - első teljes profil | 33 siker / 1 határidőhiba. Az új felismerési eset a korábbi 25 másodperces keretben nem fejeződött be; a takarítás sikerült. |
| R3b - végső célzott profil | 8/8 siker. Az azonosító nélküli indulás, természetes JOIN és újraindítás utáni megőrzés is ellenőrizve. |
| R4 - bővített teljes profil | 38/38 siker, a felismerési esetekkel együtt; külön 42/42 coordinator-eszközteszt. |

A végső célzott felismerési eset 72,36 másodpercet vett igénybe az előkészítéssel és takarítással együtt. A műveleti keretet a hidegkalibrációhoz hasonló 140 másodpercre igazították. Ez nem a hiba eltüntetését jelentette: a feltételek és a nyers események továbbra is kötelezőek maradtak. A mentési sorrend is pontosodott, hogy sikertelen frekvenciaírás után ne társulhasson régi kalibráció az új hálózathoz.

### Tartós szinkronizáció és a tesztvezérlő saját hibái

A rendszer további feladata konfigurációs rekordok és csoporttagságok továbbítása volt. A tesztnek itt a beérkezést, az alkalmazást és a tartós tárolást is külön kellett kezelnie. A sikerfeltételhez tartozott a pontos visszaolvasás, az újraindítás utáni megőrzés és az APPLIED visszaigazolás, amely a tartós alkalmazásról adott protokollszintű jelzést.

A dokumentált esetek a 128 rekordos maximális szűrt adathalmaz átvitelét, a visszavonást, a hozzárendelés megszüntetését, a kapcsolatkimaradást és az APPLIED ismétléseit is vizsgálták. Ezek generikus konfigurációs szinkronizációként érthetők: a lényeg az volt, hogy a node a neki szánt teljes és érvényes állapotot használja, majd ezt újraindítás után is megőrizze.

A rendszerhibák egy része a tesztvezérlőben volt. Egy megszakított UART-írás félbehagyott gateway-választ hagyott a vonalon, amelybe egy életjel kezdődött bele; a coordinator CRC-ellenőrzése ezt helyesen elutasította. A nyers felvétel alapján a javításnak a keret befejezését és a közös küldési út sorrendjét kellett biztosítania.

Más esetekben az emulált gateway ismételt válaszai vagy az automatikus fixture-forgalom zavarta a rövid rádiós kézfogást. A javítások az ismételt válaszok összevonását és a tesztforgalom időzítését érintették. A firmware állapotát és a teszt környezetét ezért egyaránt ellenőrizni kellett; egy időtúllépés önmagában nem azonosította a hibás komponenst.

| Emberi döntés vagy korrekció | Mi változott tőle? |
| --- | --- |
| Valódi rendszerpróbák kérése a kódellenőrzések után. | A sikeres host teszt mellett az RF- és UART-együttműködés is vizsgálatot kapott. |
| A rádiózás alatti UART-túlcsordulás megjelölése. | Mérhető terhelési profilok, negatív kontrollok és kapcsolódó firmware-/hostjavítások készültek. |
| Az automatikus hálózatfelismerés hiányának jelzése. | Megváltozott a teszt előfeltétele és a bizonyítandó felhasználási helyzet. |
| Az eltérően viselkedő harmadik coordinator kizárása. | Szűkebb, pontosan körülírt pad kapott minősítést; a harmadik eszköz problémája nyitva maradt. |

A Codex feladata a források összevetése, a tesztek és javítások megírása, a korábban engedélyezett futások végrehajtása és a jelentések elemzése volt. A szerző biztosította a rendszerismeretet és felülvizsgálta a működési követelményeket. A jelentett sikert a rögzített bizonyítékokhoz kellett kötni.

### Eredmények változatonként, a hibákkal együtt

A tesztszámok nem adhatók össze egyetlen közös sikeraránnyá. Más volt a firmware, a tesztkatalógus, a példányszám és esetenként az induló állapot. A belső bizonyítékjegyzék a forrás- és image-manifeszteket az alábbi semleges futásjelölésekhez rendeli.

| Futás / változat | Eredmény | Érvényességi kör |
| --- | --- | --- |
| R1 - UART-javítások | 42/42; 34/34; 1280/1280 | Két coordinator, egy node; a soros terhelés külön profil. Takarítás sikerült. |
| R2 - közös RF-mechanika | 42/42; 34/34 | Külön forrás-/image-állapot. Takarítás sikerült. |
| R3a / R3b - felismerés | 33 siker + 1 hiba; majd célzott 8/8 | A hibás teljes és a végső célzott futás külön bizonyíték. |
| R4 - bővített felismerési profil | 42/42; 38/38; 121/121 natív | Valódi RF-es rendszerpróba és külön host ellenőrzések. Takarítás sikerült. |
| R5 - későbbi visszaellenőrzés | Csoport: 5/5; unicast: 7/7; teljes: 35 siker + 3 hiba | A teljes futás sikertelen, lefedettsége nem teljes; a helyreállítási állapot sikeres. |
| R6 - újabb kulcs- és csoportszinkron-minősítés | Célzott fizikai profil: 4/4; teljes fizikai profil: 28/28; natív ASan/UBSan: 124/124 | Egy kiválasztott node–coordinator pár, PC-emulált gateway UART. Mindkét fizikai profil végrehajtása, lefedettsége és helyreállítása sikeres. |

Az R6-jelentések a kulcs- és csoportszinkron újabb firmware-állapotát vizsgálták. A fizikai próbák többek között az ACK-vesztést, a maximális katalógust, az üres állapotokat, az újraindítást és a megszakított cserét fedték le. A forrásellenőrzési checkpoint 835 fájlnál nem talált eltérést a végső manifesthez képest. Ez a forrás és a minősített binárisok közötti dokumentált kapcsolat; a commit létrehozása nem jelentett új buildet vagy hardverpróbát.

Az első teljes kísérletet egy másik, működő coordinator rádiós jelenléte zavarta meg. A kiválasztott eszközpár elkülönített újrafutása 28/28 sikerrel zárult. A külső eszköz rádióját és beállításait utána visszaállították; a helyreállítást külön jegyzőkönyv rögzíti. A célzott és teljes profil visszajátszásánál 1256/1256, illetve 3238/3238 csomag egyezett, érvénytelen keret nélkül. Ezek az R6 saját capture-jei; nem az R4 7006 eseményének újraszámlálásai.

R5-ben egy UART-vételi túlcsordulással összefüggő unicast időtúllépés jelentkezett, a végső adatfolyam-ellenőrzés pedig parserhibát jelzett. A csoportszinkron-esetben az első JOIN-ACK eldobása látszott, de az elvárt friss JOIN nem került a rögzítésbe. Ez három hibás eset, és nem bizonyít három egymástól független gyökérokot.

A későbbi célzott próbák sikere ezért nem írhatja felül a teljes futás hibáit. A történeti beszélgetés szerint a coordinatorokat stabil firmware-re állították vissza, és a három eszköz EEPROM-visszaolvasása egyezett a mentésekkel. Ezt a helyreállítási közlést külön kell kezelni az R5 tesztjelentés saját takarítási státuszától.

Egy másik, régebbi kommunikációs formátumra épülő node-változat 16 UART- és 20 rendszertesztes eredménye nem szerepel az összesítésben. Annak külön hardver- és protokollváltozata van; nem igazolja a fenti image-eket. Az esettanulmány sem a mai munkakönyvtár, sem egy későbbi kiadás általános minősítése.

## A rögzített adatok bizonyító ereje és korlátai

A csomagnapló a host által látott soros adatút bizonyítéka. Az utólagos visszajátszó ellenőrzi az események sorrendjét és a nyers adatrészletek SHA-256 lenyomatát, majd a vételi adatokat újra dekódolja. A vizsgált kódban az újra dekódolt és a rögzített csomagok számának egyezése a zárófeltétel; nincs teljes, csomagonkénti mező-összehasonlítás.

| Ellenőrzés | Rögzített eredmény | Pontos értelmezés |
| --- | --- | --- |
| R1 rendszer-visszajátszás | 6480 dekódolt / 6480 rögzített; 0 hibás keret | Soros capture újrafeldolgozása, nem RF-csomagszám. |
| R4 rendszer-visszajátszás | 7006 / 7006; 0 hibás keret | Az eltérő futás saját adatfolyamának ellenőrzése. |
| R3b célzott visszajátszás | 773 / 773; 0 hibás keret | A végső célzott futás bizonyítéka. |

Az RF-viselkedésre a valódi eszközök állapotai, a fogadott és továbbított adatok, a nyugtázott sor és a rádiós számlálók együtt adnak bizonyítékot. A host-felvétel nem független, levegőből rögzítő RF-sniffer, és nem mér közvetlenül rádiós hullámformát vagy minden elveszett adást.

A resident firmware megfigyelhetőségért cserébe változtat a működési környezeten: aktívan tartja a vezérlő UART-hoz szükséges órajelet, és szoftveres bemeneteket is enged. Az ebből mért idő nem azonos a normál firmware fizikai ébredési idejével vagy alvási fogyasztásával. A szenzor- és kontaktusinjektálás az utána következő logikát teszteli; nem az érzékelő elektromos vagy mechanikai minőségét.

A történeti teljes futások beállításokat törlő takarítást is alkalmaztak, és több esetben a tesztfirmware maradt telepítve. A „takarítás sikerült” ezért nem jelenti automatikusan az eredeti felhasználói konfiguráció és kiadási firmware visszaállítását. A számítógépes gateway-emuláció szintén nem a fizikai gateway, a teljes háttérrendszer vagy a terepi rádiós környezet minősítése.

**A keretrendszer eredménye.** A létrejött keretrendszer ismételhető módon képes összekapcsolni a soros vezérlést, a valódi rádiós kommunikációt, a hibainjektálást és az ellenőrizhető jelentést. Új firmware esetén a hozzá tartozó profil újrafuttatása szükséges. Az esettanulmányhoz nem készült friss hardverfutás: az állításokat meglévő jelentések, nyers capture-ök, manifesztek, forráskód és a fejlesztési beszélgetések összevetése támasztja alá.

**Átvihető munkamódszer.** Először a felhasználási helyzetet kell megfogalmazni, majd az ingert, az elvárt állapotot és a megfigyelési pontot kijelölni. A hiányzó működést egy sikeres teszt nem fogja felismerni, ha előfeltételként már megkapta. Ebben a munkában az emberi korrekció éppen ezt a vakfoltot tette láthatóvá.


## Nyitott projektfeladatok

Az R6 újabb firmware-állapota sikeres teljes profilt kapott, ezért a projekt nem kizárólag az R5 sikertelen futásánál tart. Az R5 három hibájának egyenkénti lezárását az eltérő tesztkatalógusú R6-sikerből nem lehet megállapítani; ehhez esetenkénti megfeleltetés vagy ugyanazon profil ismétlése szükséges. A korábban kizárt harmadik coordinator eredeti eltérésének okát az R6 elkülönített próbája önmagában nem tárja fel. A fizikai gateway, a háttérrendszer, a valódi kontaktusok és érzékelők, valamint az alvási fogyasztás és a terepi rádiós környezet további minősítési körök. A visszajátszás csomagonkénti, teljes mezőegyezésének ellenőrzése szintén további fejlesztési lehetőség.

## Források és mellékletek

A [rögzített futáseredmények](data/ellenorzott-eredmenyek.json), a [bizonyítékok értelmezési jegyzéke](data/forrasjegyzek.md) és az ábrák együtt olvashatók. A számok a megőrzött jelentések, soros capture-ök, forrás- és firmware-manifesztek, valamint a fejlesztési beszélgetések összevetéséből származnak. A promptok szerkesztett parafrázisok. A publikációs csomag anonimizált összesítést ad; a nyers capture és az egyedi eszközadatok a tulajdonosi archívumban maradnak.
