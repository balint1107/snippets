---
layout: default
codename: LocalAgentBenchmark
title: "Helyi kódolóügynökök mérése Codex segítségével"
tags: snippets mieset
authors: Béres Bálint
---

<style>
/* Hosszú inline azonosítók és fájlnevek tördelése a tanszéki sablonban. */
.main-content :not(pre) > code { overflow-wrap: anywhere; }
</style>

# Helyi kódolóügynökök mérése Codex segítségével

A vizsgálat a helyi nyelvi modellek mérnöki részfeladatokra való alkalmazhatóságát értékelte. A munkamegosztásban a Codex pontosította a feladatot és ellenőrizte a módosítást, a helyi modell pedig a kódot készítette el. Az értékelés a meglévő hardveren elérhető működést vizsgálta. A költségcsökkentés lehetséges előnyként szerepelt, számszerű megtakarításmérés nem készült.

A fejlesztés során a Codex segítségével elkészült egy elkülönített munkapéldányokon dolgozó prototípus, majd több összehasonlító kísérlet. Az előre rögzített mérésben két helyi modell három javítási feladatot kapott, három-három véletlenmaggal. **Mindkét modell végső kódja 6/9 próbában átment a független ellenőrzéseken, teljes átadás azonban a Devstralnál 3/9, a Qwen3-Codernél 0/9 alkalommal történt.**

Az eredmények alapján a sikeres kódjavítás mellett a dokumentálás és az átadás befejezését is külön értékelni kell. A vizsgálat két hibát azonosított az ügynököt vezérlő szoftverben. elavult hibajelzést adott vissza, illetve eldobhatta a frissen beolvasott fájl tartalmát. Az eredmény ezért a vizsgált modellek és munkafolyamatok együtteseire vonatkozik, és nem állít fel általános modellsorrendet.

Az esettanulmány a megőrzött kódra, feladatleírásokra, naplókra és ellenőrzési eredményekre épül. A promptpéldák az eredeti kérések magyarra fordított, szerkesztett parafrázisai; a válaszok tartalma szerzői összefoglalóként szerepel. Az ábrák a mentett adatokból készültek, illetve a dokumentált működést szemléltetik. Nem alkalmazásképernyőképek. A gépnevek és magánútvonalak nem szükségesek a történet megértéséhez.

## Tanulságok

- **A kódellenőrzés és a teljes átadás külön mérőszám.** Az előbbi a javítás vizsgált viselkedését, az utóbbi a munkafolyamat lezárását is megköveteli.
- **Az eszközhasználatot külön kell próbára tenni.** Egy szövegként kiírt fájlolvasási kérés nem jelenti azt, hogy a modell hozzájutott a fájlhoz.
- **A látható tesztek sikere után is kell önálló ellenőrzés.** A dekóder egyik korábbi változata mind a 21 referenciakategóriát teljesítette, mégis túllépte a megengedett pufferméretet.
- **A gyors generálás önmagában nem mutatja meg a használhatóságot.** A korai megállás rövid időt, de sikertelen munkát eredményezhet.
- **A folytatás lehetőségét és hasznát külön kell igazolni.** A prototípus megőrizte a javítást, de a 15 mérési folytatás nem adott új teljes átadást.

## Az eredmény használata

A [próbánkénti CSV](data/probak.csv) mind a 18 kísérletet tartalmazza. A `final_code_checks_passed` a megengedett folytatás utáni végső kód ellenőrzését, a `complete_delivery` a teljes átadást jelzi. Az [összesítő JSON](data/osszefoglalo.json) a modellenkénti eredményeket és a befagyasztott mérőkód azonosítóját adja meg.

A tanulmány könyvtárából Python 3-mal újraszámolható a két fő mutató. A parancs csak a mellékelt adatokat olvassa.

```sh
python3 - <<'PY'
import csv
from collections import defaultdict

counts = defaultdict(lambda: [0, 0, 0])
with open("data/probak.csv", newline="", encoding="utf-8") as source:
    for row in csv.DictReader(source):
        counts[row["model"]][0] += 1
        counts[row["model"]][1] += row["final_code_checks_passed"] == "True"
        counts[row["model"]][2] += row["complete_delivery"] == "True"
for model, (trials, correct, complete) in sorted(counts.items()):
    print(f"{model}: kód {correct}/{trials}, teljes átadás {complete}/{trials}")
PY
```

A várt eredmény Devstralnál **6/9 és 3/9**, Qwen3-Codernél **6/9 és 0/9**. Például a 101-es maggal futó Qwen időzítőjavítása sikeres kódellenőrzést kapott, a teljes átadás mezője mégis hamis. A két oszlop együttes olvasása megmutatja a befejezett feladat és a részben sikeres javítás közötti különbséget.

A prototípus felügyelt javítási kísérletekhez használható. Az ismételt forrásverzió-ellenőrzéskor a projekt továbbra is a `48df202` állapotot mutatta; új benchmarkeredmény nem állt rendelkezésre. A 18 próba számai a korábban rögzített `70f631c` mérési alaphoz tartoznak. A két vezérlőszoftver-hiba javítása és a rögzített feladatsor újramérése nyitott feladat. A közvetlen Codex-munkával összevetett teljes költség és review-idő méréséhez további kísérlet szükséges.

## A munkafolyamat tanulságos részletei

### A prototípus és a munkamegosztás

A kiinduló feladat a helyben tárolt, tömör modellmemória vizsgálata volt. A szerző ezt kisebb kódolómodellek és Codex-alapú irányítás együttműködésének vizsgálatára módosította. A következő feladat a meglévő infrastruktúra felmérése, a prototípus elkészítése és a Codexszel való összekapcsolása lett. A megvalósult rendszer feladatdelegálást vizsgált; tanult, látens memóriát nem építettek hozzá.

A helyi szerver NVIDIA RTX 3090 kártyájának 24 GB memóriája lehetővé tette a kiválasztott modellek kipróbálását. A Codex a feladatot egy MCP-eszközkapcsolaton keresztül küldte el. Az MCP itt az elérhető műveletek szabványos felületét adta; az SSH a kapcsolatot biztosította a munkát végző szerverhez. A helyi modellek Ollama futtatókörnyezetben működtek.

![A dokumentált feladatdelegálás és ellenőrzés sematikus ábrája](images/01-munkafolyamat.png)

*1. ábra. A helyi modell elkülönített másolatot módosít. A visszaadott javítás önálló ellenőrzése és átvétele külön lépés; a prototípus nem írja át az eredeti projektet.*

A modell fájlokat olvashatott és szerkeszthetett, valamint parancsokat és statikus elemzőket indíthatott egy hálózat nélküli Docker-környezetben. Az eredeti forrástár helyett eldobható munkapéldányt kapott. A rendszer a módosítást, az eszközhívásokat és a teszteredményeket megőrizte. A feladat egy rögzített forrásverzióból indult; a forrástár nem mentett változásai nem kerültek bele.

A szerző további modellek felvételét, a tényleges eszközhasználat ellenőrzését és a C/C++ elemzők elérhetővé tételét is kérte. A Codex készítette el a modellnyilvántartást, az ellenőrző próbákat, a munkafolyamatot és a méréseket. A helyi modell feladata a kijelölt kódrész javítása maradt. A feladathatárok meghatározása és az elfogadási feltételek felülvizsgálata a szerző felelőssége maradt.

### A korai eredmények felülvizsgálata

Az első összehasonlítás egy adatfolyam-dekódert használt. Ez a program egymás után érkező bájtokból állít össze üzeneteket. Fel kell ismernie az üzenethatárokat, kezelnie kell az adatként előforduló speciális jelölőket, és hibás bemenet mellett is korlátoznia kell a tárolt adatmennyiséget. Itt több olyan hiba lehetséges, amely a szokásos példákon nem látszik.

A korai Qwen2.5-változatok fájlolvasási kéréseket írtak ki szövegként, de nem a futtató által végrehajtható eszközhívásként adták át őket. Emiatt a kérések nem hajtódtak végre. Egy ilyen sikertelen delegálásból nem lehetett tisztán a modell kódolási képességére következtetni. A következő lépés ezért a valódi olvasást, írást és parancsvégrehajtást ellenőrző kompatibilitási próba lett.

A Devstral eredményromlása után a szerző a futási feltételek változásának vizsgálatát kérte. A Codex a mentett nyomokat összevetve megállapította, hogy a modell és több beállítás azonos maradt, a prompt viszont jelentősen kibővült. Két futásból még nem lehetett eldönteni, hogy a különbség oka a prompt vagy a generálás változékonysága. A szerző ezért páros összehasonlítást kért.

```text
Futtasd a rövid és a kibővített promptot öt-öt alkalommal,
azonos beállításokkal és rögzített véletlenmagokkal.
Azt hasonlítsd össze, milyen megbízhatóan készül el a feladat.
```

Mind a tíz változat teljesítette a látható ellenőrzéseket, a teljes referenciavizsgálaton azonban egyik sem ment át. A rövid prompt négy párban jobb pontszámot adott, egyben döntetlen született. Ez öt pár és egy feladat leíró eredménye volt; nem bizonyította, hogy általában a rövidebb prompt jobb.

Minden változat elhibázta ugyanazt az üzenethatár utáni helyreállítási esetet. A szerző kérésére az eset bekerült az elfogadási tesztekbe, majd ugyanazzal az öt maggal megismételték a futást. A konkrét hiba javítása 0/5-ről 4/5-re javult. A teljes elfogadási feltétel továbbra sem teljesült. A legjobb, 21/21 referenciakategóriát teljesítő változat kifutott a körkeretből, egy későbbi független próba pedig mind az öt jelöltben új pufferméret-hibát talált.

A korlát 66 bájt volt, de egy ezer, speciálisan kódolt adatbájtból álló bemenetnél mind az öt változat ezer bájtot tartott meg. Az üzenet tartalma ezért akkor is növelhette a puffert, amikor már el kellett volna dobni. Ez konkrét oka volt annak, hogy a sikeres tesztjelzés mellett új ellenőrzést is kellett készíteni.

### A rögzített mérés feltételei

A munkafolyamatot időközben folytathatóvá tették: egy új próbálkozás az előző megőrzött javításából indulhatott, konkrét visszajelzéssel. Megjelent a csak olvasó vizsgálati mód, a célzott szövegcsere, a hátralévő körök jelzése és az elakadás felismerése is. Egy külön időzítő-próbában a folytatás működött; ez azonban még nem mutatta meg az általános befejezési megbízhatóságot. A szerző ezt követően a tesztek és a teljesítmény értékelését kérte.

Az új mérés a `70f631c` forrásverziót rögzítette. A feladatok, bemenetek, ellenőrzőösszegek és beállítások a generálás előtt elkészültek. Két modell, három feladat és három véletlenmag adta a **18 próbát**. A magok 101, 202 és 303 voltak; a modellek futtatási sorrendje váltakozott.

| Feladat | Elvárt javítás | Külön végzett ellenőrzés |
|---|---|---|
| 16 bites időzítő | A körbeforduló számláló helyes különbsége, a nulla eltérést is beleértve | 141 072 állítás különböző számlálóállásokon |
| C összegző | Kezdeti nulla érték, üres bemenet kezelése | 10 003 eset, fordítói ellenőrzés és UBSan |
| Adatfolyam-dekóder | Üzenet előtti adatok figyelmen kívül hagyása, hibás jelölt eldobása a következő határig | 21 referenciakategória, négy további invariánsvizsgálat, 2448 hibáselőtag- és darabolási eset |

Az UBSan futás közben keres meghatározott, nem definiált C-viselkedéseket. Az invariáns olyan szabály, amelynek a feldolgozás közben is teljesülnie kell, például a pufferméret felső korlátja. Ezek a véges ellenőrzések erősebb bizonyítékot adtak a látható példáknál, de nem bizonyították a teljes helyességet. A hibás kiinduló programok megbuktak, az ismert helyes kontrollok átmentek rajtuk a modellfuttatások előtt.

A Devstral Small 2 24B 16 384, a Qwen3-Coder 30B 8192 tokenes kontextuskeretet kapott. A hőmérséklet 0,1, a kimeneti korlát hívásonként 4096 token volt. Az összehasonlítás a telepített profilokra, eltérő kontextuskeretekre vonatkozott. A Qwen3 8B kimaradt, mert az új, célzott szerkesztőeszköz használatát nem teljesítette a minősítő próbán.

Minden próba 12 kezdő kört, szükség esetén legfeljebb egy nyolckörös folytatást engedett. A folytatás új beszélgetést kapott a szülő javításával és előre megírt, konkrét visszajelzéssel. Az első próbák előtt a modell gyorsítótárát visszaállították; a folytatások megtartották a betöltött modellt. Minden kísérlet megmaradt, kézi kódjavítás és kedvező újrafuttatás kiválasztása nélkül.

### Helyesnek ellenőrzött kód és teljes átadás

Teljes sikerhez három feltételt kértek egyszerre: a munkafolyamat adjon áttekintésre kész, `review_ready` eredményt, készüljön el a `docs/changes.md` változásleírás, és minden független kódellenőrzés sikerüljön. A `review_ready` állapot önmagában nem jóváhagyás: a munkafolyamat saját feltételeinek teljesítését jelenti.

![A kódellenőrzés és a teljes átadás eredménye a két modellnél](images/02-eredmenyek.png)

*2. ábra. A megengedett folytatás utáni végső jelöltek eredménye. Mind a négy oszlop nevezője kilenc próba. A teljes átadások a kódellenőrzésen átment jelöltek részhalmazai; az oszlopok nem adhatók össze.*

| Feladat | Devstral: kódellenőrzés / teljes átadás | Qwen3-Coder: kódellenőrzés / teljes átadás |
|---|---|---|
| Időzítő | 3/3 / 3/3 | 3/3 / 0/3 |
| C összegző | 3/3 / 0/3 | 3/3 / 0/3 |
| Dekóder | 0/3 / 0/3 | 0/3 / 0/3 |
| Összesen | **6/9 / 3/9** | **6/9 / 0/9** |

Az egyszerűbb javítások több esetben sikeresek voltak. Az ügynökök mégis ismételt ellenőrzésekbe kerülhettek, kihagyhatták a változásleírást vagy elfogyaszthatták a keretüket. A Devstral három teljes átadása már az első próbálkozásban megvolt. A hat Devstral- és kilenc Qwen-folytatás ezt nem növelte.

A dekódernél a Devstral végső jelöltjei teljesítették a korábbi 21 kategóriát és a négy új invariánsvizsgálatot is. A további előtagpróbákon azonban hibás bemenet belsejéből érvényesnek látszó üzenetvéget fogadtak el. Egy ilyen jelölt a munkafolyamat szerint áttekintésre kész volt. A Qwen dekóderjelöltjei megtartották a kiinduló hibákat. A kétféle sikertelenség ezért más történetet takar; az összesített nulla önmagában ezt nem mutatná meg.

### A sebességmutatók értelmezése

| Mutató | Devstral | Qwen3-Coder |
|---|---:|---:|
| Medián helyi idő próbánként, folytatással | 62,35 s | 27,12 s |
| Összes helyi idő, a kilenc próbára | 662,98 s | 233,73 s |
| Generált token | 18 410 | 12 292 |
| Futásidejű bemeneti tokenszámláló | 424 230 | 253 412 |
| Generált token / generálási másodperc | 42,3 | 107,2 |

A token a modell szövegfeldolgozásának egysége, nem azonos egy szóval. A generálási sebesség a kimenet előállítását méri: nem tartalmazza a modell betöltését, a bemenet feldolgozását és az eszközök idejét. A bemeneti tokenszámláló a hívások futásidejű összesítése, nem egyedi szövegmennyiség vagy fizetett felhőhasználat.

![Az összes helyi idő és a folytatások ideje](images/03-idok.png)

*3. ábra. A 18 próbához tartozó helyi idő összesen 896,71 másodperc. Ebből a 15 folytatás 325,98 másodpercet tett ki, új teljes átadás nélkül. Ez az idő az összesen része, nem hozzáadandó érték.*

A Qwen gyorsabban generált és rövidebb időt töltött a próbákon. A dekódernél a rövid idő korai megállást is jelentett. Ebből nem következik gyorsabb sikeres feladatmegoldás. Az összidő és a medián a sikertelen próbákat is tartalmazza; nem egy elkészült javítás várható elkészítési ideje.

A teljes mérési futás a külön ellenőrzésekkel és a futtatási többlettel együtt 952,90 másodperc volt. Ebben előre meghatározott, automatikus visszajelzés működött. **Nem mértek fizetett Codex-felülvizsgálati költséget, emberi ellenőrzési időt vagy pénzbeli megtakarítást.** A korábbi külön Codex-próbák sem adnak azonos protokollú kontrollcsoportot ehhez a 18 próbához.

### Két hiba a vezérlőszoftverben

Az ügynök a modell mellett eszközöket, előzménykezelést és leállási szabályokat is jelent. A mérésben két külön reprodukció mutatta meg, hogy ezek hibája érdemben korlátozza az eredmények értelmezését.

#### A megoldott hiba továbbra is aktuálisnak látszott

A vezérlő eltárolta a legutóbbi hibát, és újabb körökben visszaadta a modellnek. Sikeres újraellenőrzéskor azonban nem törölte ezt. A reprodukcióban ugyanaz az ellenőrzés előbb megbukott, egy szerkesztés után átment, a következő állapotüzenetben mégis a régi hiba maradt.

Ez a C összegző történetében különösen félrevezető lehetett: a javítás után a modell továbbra is a nem inicializált változó korábbi diagnosztikájával találkozott. A naplókban a Devstral sikeres újrafuttatás után is hivatkozott erre. A jelenség megmagyarázhatja az ismételt ellenőrzések egy részét, de a mérés nem választotta külön a hiba okozati hatását. Nem állítható, hogy nélküle minden ilyen próba befejeződött volna.

#### A modell nem kapta meg a beolvasott fájlt

A kontextuskeret az egyszerre átadott feladatleírás és előzmények méretét korlátozza. A vezérlő ezért régebbi üzenetcsoportokat távolított el. A probléma az volt, hogy ha a legújabb fájlolvasás eredménye önmagában túl nagy volt, azt is teljesen eldobhatta.

A külön reprodukció 8192 tokenes kontextus és 4096 tokenes kimeneti keret mellett egy 8015 karakteres eszközválaszt adott a rendszernek. A megmaradó csomagból a teljes legújabb olvasási váltás hiányzott. A Qwen dekódernaplóiban ismétlődő olvasások látszottak: a modell kérte a kódot, de a következő körben nem feltétlenül kapta meg.

Ilyen helyzetben több kör engedélyezése önmagában nem oldja meg a problémát. A modell ugyanazt az információt kérheti újra, miközben a vezérlő újra eldobja. A kisebb kontextuskeret és a hibás előzménykezelés együtt különösen korlátozta ezt a profilt.

A befagyasztott mérőkódot a futás közben nem módosították. A 78 meglévő teszt, a Ruff, a tényleges elkülönített futtatás és az elemzőpróbák korábban sikerültek, de ezt a két helyzetet nem fedték le. Az eredményekhez ezért a hibákat és reprodukcióikat is meg kellett őrizni. A javításuk utáni újramérés további feladat maradt.

### A szerző döntései és a Codex feladatai

| Szerzői követelmény vagy korrekció | A Codex munkája | Következmény |
|---|---|---|
| Kisebb modellek dolgozzanak, a Codex irányítson és ellenőrizzen | A meglévő gép felmérése, elkülönített helyi munkás elkészítése | Kipróbálható prototípus készült új hardver vásárlása nélkül |
| Legyen modellnyilvántartás és tényleges eszközpróba | Profilok, minősítés, új modellek bekötése | A kompatibilitás külön ellenőrizhető lett a kódminőségtől |
| A helyi ügynök használhasson cppchecket és clang-tidyt | Elemzőeszközök és javítási visszacsatolás | Egy C hiba javítható részfeladattá vált; az elemzők nem bizonyították a protokoll helyességét |
| Miért romlott a Devstral eredménye? | Korábbi beállítások és nyomok összevetése | Az egyetlen futás alapján tett következtetést páros mérés váltotta fel |
| Azonos magokkal hasonlítsuk össze a promptokat, majd adjuk hozzá a hiányzó esetet | Két rögzített kísérlet, minden változat megőrzése | Látható lett a konkrét javulás és a megmaradó hiba is |
| Vizsgáld felül a használhatóságot, fejleszd a felügyeletet, majd mérj | Új ellenőrzések, folytatás, háromfeladatos értékelés | Külön eredmény lett a kódhelyesség, a befejezés és a vezérlőszoftver megbízhatósága |

Az önálló ellenőrzések egy részét a Codex készítette és futtatta. A „független” itt azt jelenti, hogy a helyi kódolómodell munkaterén kívül, külön elfogadási logikával futottak. Ez nem külső szervezet auditja, és nem helyettesíti az ellenőrzések szakmai felülvizsgálatát.

### További alkalmazás és fejlesztési feladatok

A prototípus a vizsgált állapotban felügyelt javítási kísérletekre használható. Egy jól körülhatárolt feladathoz a következő szerkesztett minta adhat kiindulást:

```text
Javítsd a 16 bites számláló különbségét: 65530 után 3 esetén
9 legyen az eltelt érték, azonos bemeneteknél pedig 0.
Az interfészt és a teszteket őrizd meg. Csak a függvényt és
a változásleírást módosítsd. Futtasd a megadott ellenőrzéseket,
és add át a javítást felülvizsgálatra. Elakadáskor őrizd meg
az addigi munkát és jelezd a konkrét akadályt.
```

A következő fejlesztésnek a már megoldott hibák visszavonását, a friss eszközválasz megőrzését és a hátralévő átadási követelmények világos jelzését kellene céloznia. Ezek javaslatok; hatásukat a rögzített feladatsor újramérésével lehetne igazolni. A gazdaságossághoz pedig azonos feladatokon kellene összevetni a közvetlen Codex-munkát a helyi javítással és felülvizsgálattal, a teljes költség és végső helyesség mérésével.

A három kis, mesterséges javítás és modellenként három mag feltáró bizonyíték. Nem mondja meg, hogyan működne a rendszer egy nagy firmware-módosításban, hardveres próbán vagy hónapokon át. A történet használható eredménye a prototípus mellett egy pontosabb elfogadási rend: az elkészült kód, a teljes átadás és a megbízható eszközműködés külön bizonyítékot igényel.

## Források és ellenőrzési határok

A fő forrás a „Find efficient encoded LLM memory” fejlesztési beszélgetés és a rögzített mérés megőrzött jelentése, összesített adatai, mind a 33 feladatfutás javításai és nyomai. Az előzménykísérletek külön adatsorok, eredményeik a 18 próbás mérés mellett külön szerepelnek.

- A fő mérés: *Bounded-agent performance evaluation*, a hozzá tartozó JSON-eredményekkel és archivált futásokkal.
- Az előzmények: az öt páros promptpróba, az öt üzenethatár-helyreállítási újrafuttatás és a felügyelt munkafolyamat ellenőrzései.
- A működés értelmezéséhez: a prototípus projektleírása, tervezési dokumentációja, a felügyelt munkafolyamat leírása és az előzménykezelő forráskód.

A részletes megfeleltetés és a publikációs ellenőrzések a csomag [forrásjegyzékében](data/forrasjegyzek.md), a próbánkénti számok a [mellékelt CSV-ben](data/probak.csv) találhatók.

A közölt fő mutatókat a megőrzött exportokból újraszámították. A forrásellenőrzés a `48df202` állapot dokumentációjára és az érintett vezérlőkódra terjedt ki. A forrástár tiszta volt. Új modellfuttatás, javítás vagy hardverpróba nem történt. A történeti teszteredmények a fennmaradt bizonyítékok alapján szerepelnek.
