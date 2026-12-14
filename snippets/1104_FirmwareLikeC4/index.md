---
layout: default
codename: FirmwareLikeC4
title: "Firmware architektúra feltárása és a LikeC4 szerkesztő továbbfejlesztése MI segítségével"
tags: snippets mieset
authors: Béres Bálint
---

<style>
/* Hosszú inline azonosítók és fájlnevek tördelése a tanszéki sablonban. */
.main-content :not(pre) > code { overflow-wrap: anywhere; }
</style>

# Firmware architektúra feltárása és a LikeC4 szerkesztő továbbfejlesztése MI segítségével

A feladat egy több repozitóriumból álló mikrokontrolleres rendszer navigálható architektúramodelljének elkészítése volt. A modellnek a modulkapcsolatoktól a csomagváltásokig és az azokat megvalósító fájlokig kellett vezetnie. A vizsgálat a csomópont (node), a rádiós koordinátor (coordinator) és a hálózati átjáró (gateway) együttműködésére terjedt ki. A csomópont és a koordinátor közös firmware-könyvtárat használ; külön tesztprojekt segíti a vizsgálatukat. Egy egyszerű dobozábra nem mutatta meg, melyik rész mit birtokol, ki hívja a másikat, és mikor tekinthető egy rádión átvitt parancs végrehajtottnak.

Az OpenAI Codex feltárta a dokumentációt és a forrásokat, felépítette a modellt, átvitte a diagramokat és módosította a szerkesztőt. A szerző határozta meg a nézetek hierarchiáját, azonosította a hiányzó kapcsolatokat, és jelezte az olvashatósági és mentési hibákat. A munka eredménye **53 eredeti diagramot átvevő, helyben futó LikeC4-munkatér**, forráskapcsolatokkal, saját változáskiemeléssel és szerkesztőjavításokkal.

A történetben a vizuális forma műszaki kérdéseket tett ellenőrizhetővé: egy nyíl iránya a felelősséget, egy szaggatott vonal a visszahívást, egy visszatérő töréspont pedig a mentés hibáját jelezte. A promptok az eredeti kérések magyarra fordított, nyelvileg szerkesztett, esetenként összevont parafrázisai. A rendszer-, termék- és protokollneveket általános megnevezések helyettesítik. A mellékelt ábrák anonimizált újrarajzolások: a modultérképek a mentett modell geometriájára épülnek, a részletábrák a dokumentált hibákat és működést szemléltetik. Nem eredeti képernyőképek.

## Tanulságok

- **A modulhatárt a kód felelőssége alapján kell kijelölni.** A könyvtárnév vagy a rétegmodell megjelenése önmagában nem mondja meg, ki birtokol egy puffert, egy időzítést vagy egy tartós adatot.
- **Az olvasható elrendezés nem igazolja a modell teljességét.** A kapcsolatok és elemek azonosságát külön ellenőrizték; tömörítés közben nem lehetett egyszerűen elhagyni egy zavaró nyilat.
- **A vizuális szabályokat tesztelhető követelményként kell rögzíteni.** A callback-vonalak elkülönítése és a feliratok helye a szerző használati visszajelzései alapján kapott ellenőrizhető feltételeket.
- **A kézi szerkesztés csak tartós mentéssel használható.** Az utolsó töréspont eltávolítása éppolyan jelentéses művelet, mint az első hozzáadása; a későn érkező válasz nem állíthatja vissza a régi rajzot.
- **A változáskiemelés felülvizsgálati jelzés.** Egy módosult C-fájl kijelölheti az érintett modult, de ebből még nem derül ki automatikusan, hogy a firmware viselkedése hogyan változott.

## Az eredmény használata

A munkatérben a **projekt → modul → komponens → fájl** hierarchiát lehet követni. A modulnézetből részletesebb ábra, majd forrásleltár vagy üzenetsorrend nyitható. A szerkezeti ábrák azt mutatják, melyik rész kihez kapcsolódik; a szekvenciák azt, hogy egy konkrét művelet milyen lépésekben fut végig. A kalibráció, az újrapróbálás és a nyugtázás így nem egyetlen „RF” doboz leírásába szorul.

A LikeC4 natív szerkesztőjében a dobozok és a vonalak elrendezése módosítható. A saját bővítés két kék fogópontot tesz a kijelölt kapcsolat végeire: ezekkel a csatlakozás a doboz széle mentén mozgatható. A Show changes kapcsoló az eredeti ábrára teszi rá a változásokat, a részletező pedig megkülönbözteti az új, módosult és törölt elemeket. A modell szöveges `.c4` fájlokban, a kézi elrendezés külön `.snap` fájlokban marad.

Ez helyi fejlesztési munkatér és helyi LikeC4-forrásváltozat. A vizsgált bővítésekhez nem tartozik közzétett upstream kiadás. A forrásfájlok és a mentett elrendezések együtt szükségesek a munkához; az esettanulmány képmelléklete önmagában nem interaktív szerkesztő.

## A munkafolyamat tanulságos részletei

### A forrásoktól a navigálható modellhez

Az első feladat vizuális dokumentációs eszköz kiválasztása és csomópont-modultérkép készítése volt. A Codex a projekt futásidejű leírását, a konfigurációszinkron menetét, majd a források kapcsolatait vizsgálta. Először Mermaid-ábrák, utána Structurizr-munkatér készült. A szerző olyan navigációt kért, amely a rádiós átvitelt és a konfigurációszinkront részletező nézetekhez vezet.

```text
A hierarchia legyen projekt, modul, komponens, fájl.
Minden nézetben következetesen szerepeljenek a modulkapcsolatok,
és a modul saját oldalán legyenek felsorolva a hozzá tartozó fájlok.
Az RF transport nézetbe a kalibráció is kerüljön be.
```

A pontosításnak kézzelfogható oka volt: a korábbi összefoglaló nem mutatott minden kapcsolatot. A Codex közös interfészleírást és forrásleltárt épített, hogy ugyanaz a kapcsolat mindkét végpont oldalán ugyanazt jelentse. Külön modult kaptak a szenzorok, a tápellátás figyelése és a riasztáskimenetek is. A modul itt logikai felelősséget jelentett: a battery monitor például más szenzorlogikával közös fájlban is szerepelhetett.

A szerző mikrokontrolleres környezethez illeszkedő modellezési szabályokat kért. Egy kis perifériameghajtó szétbontása önmagában nem javította volna az áttekinthetőséget. A fontos választóvonal a saját állapot, hardvererőforrás, időzítés vagy önállóan használt interfész lett. A megszakításból hívott és az előtérben futó lépéseket ott kellett külön jelölni, ahol ez a helyességet befolyásolja.

A modellhez az állapotát is hozzá kellett rendelni. A korai Structurizr-nézetek között a helyi kódot leíró modultérkép és újabb követelményeket bemutató szinkronterv egyaránt volt. Ezekből nem lehetett egyetlen, már megvalósított rendszerképet összeolvasni. A projekt ábraszabványa ezért megkövetelte az aktuális, tervezett és történeti állapot megkülönböztetését.

### A rajz és a firmware közötti döntési határ

A modell az alkalmazás és a közös protokollkód kapcsolatát is láthatóvá tette. A callback olyan visszahívás, amelynek szerződését a közös könyvtár adja, a konkrét termékhez tartozó működést pedig az alkalmazás köti hozzá. A szerző a parancsfeldolgozás és a konfigurációszinkron kapcsolatának elhelyezését is felülvizsgáltatta, mert az közvetlenül a rádiós unicast-megvalósításban szerepelt.

```text
A rétegek összekötését az alkalmazás callbackjei végezzék.
Minden platformon legyen külön protocol-callbacks modul.
Először mutasd meg ideiglenes ábrákon a változást;
a megvalósítás őrizze meg az ACK viselkedését.
```

Először ideiglenes ábrák készültek. A firmware módosítását a szerző később külön engedélyezte. Egy másik pontosításnál az MI rá is kérdezett, hogy csak a rajzot vagy a kódot is változtassa-e meg. Ezzel az ábra a döntés előkészítését szolgálta, és a végrehajtásnak külön ellenőrzési feladata maradt.

A lényegi különbség a nyugtázás jelentése volt. A vételi ACK azt jelzi, hogy a szállítási réteg befogadta az üzenetet. Az alkalmazásszintű visszaigazolások már a megfelelő adatok ellenőrzött, tartós alkalmazását igazolják. Az átrendezés után is a rádiós réteg birtokolta az újrapróbálást és az ACK összerendelését, a platformmodul pedig a megfelelő parancskezelőhöz továbbított.

A forrásbeszélgetés későbbi körében 107 sikeres natív tesztet és három eszköz normál, illetve resident-test buildjét rögzítették; ennél a körnél nem volt rádiós hardverpróba. Egy korábbi callback-megvalósítási lépéshez öt sikeres hardveres konfigurációszinkron-eset tartozott. Ezek eltérő állomások bizonyítékai: az öt próba nem igazolja automatikusan a később módosított összes callback-útvonalat. A közös firmware-könyvtár teljes átszervezésére tett további javaslatok szintén nem váltak ettől megvalósított eredménnyé.

### A Structurizr munkafolyamatának korlátai

A Structurizr a közös modellből kiinduló nézetekhez biztosította a modellezési alapot, de a kézi rendezés munkafolyamata nehézkes maradt. A böngészős szerkesztő egy másolatba mentett, míg a publikált nézet elrendezését más forrás állította elő. A mentési hibánál kiderült, hogy a körülbelül 4,5 MB-os munkatérhez kevés volt a fogadott kérésméret; a korlát emelése után a mentés sikerült. A visszavonás lehetőségeit is pontosítani kellett: a történet újratöltéskor vagy diagramváltáskor elveszett, és a vászonméret állítását nem fedte le.

A szerző felvetette a draw.io használatát, majd az elrendezésszerkesztés mellett előírta a forráskapcsolatokat és a változások követését is. A LikeC4-próba először a csomópont és a koordinátor rádiós nézeteire korlátozódott. Ez a teljes migráció előtt lehetővé tette a kézi szerkesztést, a forráskapcsolatokat és egy visszafordítható mintaváltozás megjelenítését. A draw.io teljes konverziója ebben a történetben felmerült alternatíva maradt.

```text
Először a csomópont és a koordinátor RF ábráit vidd át LikeC4-be.
Szeretném kipróbálni a kézi szerkesztést, a kódhoz rendelést
és a változások kiemelését. Ezután kerülhet sor a teljes munkatérre.
```

A teljes átvitel **36 szerkezeti nézetet és 17 szekvenciát** fogott össze. Az importjelentés 247 eredeti kapcsolatot és 121 megőrzött kézi elemkoordinátát rögzített; a munkatér 76 komponens forrásleltárát vette át. Az 53 nézet ugyanannak a vizsgált rendszernek a különböző részleteit ábrázolja. Az 53-as érték a nézetek száma. A későbbi elrendezés-ellenőrzés 39 szerkezeti mentést vizsgált, mert három korábbi belépési névhez alias is tartozott. A forrásjegyzék két hiányzó eszközváltozathoz tartozó fájlra figyelmeztetett, ezeket nem lehetett ellenőrzött hivatkozásnak tekinteni.

### Ugyanazok a kapcsolatok olvashatóbb vonalvezetéssel

Az átvitel után továbbra is túl sok vonal keresztezte egymást. A szerző előírta a callbackek, a visszaforduló útvonalak és a közvetlen kapcsolatok elkülönítését. A Codex elkülönített csatlakozási sávokat és derékszögű útvonalakat készített, majd az elem- és kapcsolatazonosítókat is összevetette a mentett alapállapottal.

![Csomópont modulnézet közvetlenül a migráció után](images/01-node-import.png)

*1. ábra. A migráció utáni csomópontnézet anonimizált vektorexportja a mentett modellből. A sűrű vonalvezetés megnehezíti a kapcsolatok követését. A termékspecifikus feliratok helyén semleges megnevezések szerepelnek.*

![Csomópont modulnézet a vonalvezetés átdolgozása után](images/02-node-routed.png)

*2. ábra. Az átrendezett nézet anonimizált vektorexportja. Az előző ábrával azonos elem- és kapcsolatkészlet maradt meg; a mentett modellben a közvetlen és szaggatott kapcsolatok elkülönített útvonalakat kaptak. A sűrű közvetlen hívási gráfban maradtak keresztezések.*

A koordinátornézet tömörítése előtt teljességellenőrzés készült. Az összevetés igazolta mind a 13 elem és 23 kapcsolat megőrzését, ezt követte a további tömörítés. A rendezés célja a csomagút követhetősége volt, nem a lehető legkisebb befoglaló téglalap.

### A feliratütközések javítása a könyvtárban

A szekvenciák más hibát mutattak. Egy bejövő üzenet és az azt követő önhívás felirata ugyanarra a területre került. Egy ilyen önhívás azt mutatja, hogy a résztvevő saját belső lépést hajt végre; a feliratát tehát nem lehetett egyszerűen elhagyni. A dobozok áthelyezése sem oldotta meg a szekvencialerakó külön működését.

```text
Vízszintes szakaszt tartalmazó kapcsolatnál a felirat legyen a vonal felett.
Csak függőleges vonalnál a jobb oldalra kerüljön.
Szükség esetén a LikeC4 kódját is módosítsd.
```

A Codex a rögzített LikeC4 1.60.0 helyi forrásváltozatában módosította a szekvencialerakót és a megjelenítőt. Minden üzenet külön sort kapott, a számítás a felirat mért magasságának is helyet hagyott. A javítás a kiszolgálói és a böngészős megvalósításra is kiterjedt. A telepítési patch ugyanennek megfelelő változást alkalmaz a helyben használt csomagra.

![Az egymásra csúszó szekvenciafeliratok](images/03-sequence-before.png)

*3. ábra. Az eredeti hibajelzés sematikus, anonimizált újrarajzolása: egy bejövő üzenet és a következő belső lépés felirata egymást takarja. A feliratok általánosítottak.*

![Ugyanezek a feliratok külön sorokban](images/04-sequence-after.png)

*4. ábra. A javítás elvének anonimizált szemléltetése: ugyanaz a két lépés külön sorban szerepel. Az eredeti nézet későbbi böngészős ellenőrzése is ezt a különállást igazolta; az ábra nem képernyőkép.*

A történeti ellenőrzés 17 szekvencia 313 lépésén vetette össze a forrásváltozatokat és a telepített működést. A böngészős vizsgálat a 313 felirat téglalapját is ellenőrizte. Ez a konkrét munkatér lefedése; a teljes upstream LikeC4-tesztcsomag nem futott le.

### Változások az eredeti ábrán

A szerző az eredeti nézeteken kérte a módosult komponensek és kapcsolatok piros kiemelését. A megoldás a megszokott elrendezésben jelöli a felülvizsgálandó elemeket. A saját szolgáltatás a mentett szemantikai alapállapotot hasonlítja össze a modellel és a hozzárendelt forrásokkal. A puszta dobozmozgatás külön elrendezési változás marad.

A törölt elemhez a régi elrendezés ad helyet: szaggatott, nem szerkeszthető „szellemkép” jelenik meg. Enélkül éppen a törlés tűnne el a rajzról. A megoldás külön megjelenítési réteg, nem írja át a szerkeszthető modell geometriáját. A régi hely viszont ütközhet az azóta áthelyezett dobozokkal; ezt a megjelenítés korlátjaként meg kellett őrizni.

![A saját változáskiemelés egy kipróbálási példával](images/05-change-overlay.png)

*5. ábra. A dokumentált változáskiemelés sematikus, anonimizált bemutatása. A piros megfigyelőkomponens és kapcsolata kipróbálási javaslat, nem megvalósított firmware-funkció. A törlési szellemkép külön szemléltető elem.*

A jelölés nem állít elő automatikusan helyes kódmódosítást. Egy C-fájl változása indokolhat ellenőrzést, de a puffer élettartamát, a megszakítási környezetet vagy a nyugta jelentését továbbra is a forrás alapján kell eldönteni. A kipróbált megoldás nem használt automatikus, kétirányú firmware–diagram szinkronizálást.

### Vonalvégmozgatás és a töréspontok mentése

A szerző a draw.io szerkesztőhöz hasonló, mozgatható csatlakozási pontokat kért. A saját kiegészítés a dobozhoz viszonyítva rögzíti a vonal végét, így a kapcsolat követi a doboz mozgását, és részt vesz a meglévő visszavonásban. A csatlakozást belső vezetőpontok kódolják; ezeket meg kellett különböztetni a felhasználó által törölhető kanyaroktól.

![Kék csatlakozási fogópontok a koordinátor modulnézetében](images/06-endpoint-handles.png)

*6. ábra. A mozgatható vonalvégek sematikus, anonimizált szemléltetése. Az átjáró és a koordinátor UART-interfésze közötti vonal két végén kék fogópont látható. Az eredeti nézetben a két fogópont láthatóságát a böngészőben ellenőrizték.*

**A 6. ábra olvasása.** Kövessük az átjáró és a koordinátor UART-interfésze közötti élt. Ha a koordinátor felőli végpontot a doboz másik oldalára húzzuk, majd töröljük az utolsó kézi kanyart, ugyanannak a két modellelemnek kell kapcsolatban maradnia. Mentés és újratöltés után a végpont az új oldalon marad, a törölt kanyar helyén a vezeték egyenes. A kapcsolat azonosítójának és két végének összevetése a modell épségét vizsgálja; a visszatérő kanyart a késleltetett mentéssel és újratöltéssel végzett szerkesztőpróba mutatja ki.

Az **53 átvitt nézet** a migráció terjedelme. A **22 sikeres célzott teszt** a változáskiemelést, a csatlakozást és a mentést vizsgálta. A mentett rajzok olvashatóságáról külön mérés szól: [39 elrendezésben 28 geometriai jelzés maradt](data/current-routing-quality.json). A nyitott munka ezek felülvizsgálata, majd az elrendezés és a kapcsolatazonosság ismételt ellenőrzése ugyanazon a mentésen. A publikációs csomagban a 28 jelzést tartalmazó JSON a legutóbb megőrzött geometriai audit; a szöveg frissítése nem járt új elrendezésméréssel. A bemutatott eredmény helyi modell- és szerkesztőfejlesztési kísérlet. A közös firmware-dokumentációba rendezett, minden geometriai jelzést lezáró diagramkiadás nem igazolt eredmény.

A szerző ezt követően jelezte, hogy egyes töréspontok törlés után azonnal visszaállnak. A hibának három, egymást erősítő oka volt:

| Tünet vagy művelet | Feltárt ok | A javítás lényege |
|---|---|---|
| Egy töréspont dupla kattintásos törlése más geometriát is visszaállít | Az esemény továbbjutott a teljes vonal visszaállítását kezelő elemhez | A törlést kezelő esemény útját helyben lezárták |
| Az utolsó kanyar törlése után visszatér az eredeti útvonal | Az üres pontlista nem őrizte meg egyértelműen a „kézzel kiegyenesítve” állapotot | Az explicit üres útvonal különbözik az automatikus alapgeometriától |
| Gyors szerkesztések után régi alak jelenik meg | Egy korábbi mentés után érkező frissítés felülírhatta az újabb helyi állapotot | A mentés közbeni új változás sorba kerül, az elavult frissítést geometriai ellenőrzés fogja meg |

A mentés sikerének feltétele a legfrissebb módosítás megőrzése volt a felületen és újratöltés után is. A korábbi állapothoz tartozó visszaigazolás nem írhatta felül az újabb helyi geometriát.

A történeti böngészős próba gyors egymás utáni törlést, az utolsó töréspont eltávolítását és 600 ms-mal késleltetett mentési válaszokat használt egy eldobható tesztnézetben. A hat csatlakozási geometria-teszt és a hét mentésvédelmi teszt együtt adta az akkori összefoglaló **13 tesztjét**; ez nem 13 külön mentési teszt.

## Átvett képességek és saját fejlesztések

A LikeC4 meglévő modellnyelvét, nézeteit és vizuális szerkesztési alapját használták. A [hivatalos szerkesztődokumentáció](https://likec4.dev/tooling/editors/) is leírja az élő előnézetet, a szerkesztést és a modellhez tartozó navigációt. A helyi forrásváltozat és a telepítési patch mutatja meg, mit tett hozzá ez a munka.

| Terület | Meglévő alap | Saját munka |
|---|---|---|
| Modell és nézetek | LikeC4 modellnyelv, szerkezeti és dinamikus nézetek | Structurizr- és Mermaid-import, saját hierarchia és forrásleltár |
| Elrendezés | Doboz- és kapcsolatszerkesztés, mentett layout, visszavonási alap | Vonalvezetési szabályok, tömörítés és teljességellenőrzés |
| Szekvenciák | LikeC4 üzenetsorrend és megjelenítő | Külön üzenetsorok, feliratmagasság és feliratelhelyezés javítása |
| Változások | Azonosítható modellelemek és kapcsolatok | Baseline-összevetés, forráshashok, piros fedőréteg és törlési szellemképek |
| Vonalvégek és mentés | Natív útvonalpontok és szerkesztőállapot | Kék végpontfogók, vezetőpont-védelem, üres útvonal és késői mentési válasz kezelése |

A helyi fork nem jelent upstream elfogadást. Az újratelepítési patch a rögzített verzióhoz tartozik, és ismeretlen csomagverziónál vagy megváltozott kódkörnyezetnél megáll. Egy későbbi LikeC4-frissítés ezért önálló egyeztetési és ellenőrzési feladat.

## Ellenőrzött eredmények és korlátok

A fejlesztés történeti eredményeit külön összehasonlítás vetette össze az ismételt ellenőrzéssel. A modell szintaktikai helyessége, a geometriai szabályok és a firmware helyessége eltérő kérdés.

| Vizsgálat | Bizonyíték és eredmény |
|---|---|
| Teljes migráció | A mentett importjelentés szerint 36 szerkezeti nézet, 17 szekvencia, 247 eredeti kapcsolat és 121 kézi koordináta; eltéréslista nélkül |
| Történeti vonalvezetés | A mentett jelentés 39 layout ellenőrzését és üres hibalistát tartalmaz; a közvetlen hívások minden keresztezésének megszüntetése nem volt követelmény |
| Szekvenciajavítás | A mentett jelentés 17 szekvenciát és 313 lépést fed le; a fejlesztési beszélgetés böngészős feliratellenőrzést is rögzít |
| Célzott tesztek | 9 változáskiemelési, 6 csatlakozási geometria- és 7 mentésvédelmi teszt sikerült, összesen 22 |
| Modellvalidálás | Mindhárom `.c4` forrás érvényes; a helyi nézetek megnyíltak, a javított két szekvenciafelirat külön sorban látszik |
| Ismételt geometriai ellenőrzés | 39 layoutból a csomópont- és koordinátornézethez összesen 28 szabályjelzés tartozik: 22 feliratpozíció, 5 idegen dobozt metsző kapcsolat és 1 callback–közvetlen kapcsolat metszés; elem- vagy kapcsolatazonossági eltérést nem jelzett |

Az utolsó sor fontos korlát: **a jelenlegi mentett rajzok nem teljesítik maradéktalanul a korábbi vonalvezetési szabályokat**, miközben a modell és a célzott tesztek ellenőrzése sikeres. Az eltérés eredetét ez a kiadványkészítés nem tárta fel. A történeti „ellenőrzés sikerült” állítás ezért az adott mentett jelentéshez kötött marad. A mostani figyelmeztetések a következő elrendezési felülvizsgálat feladatai.

A célzott tesztek a saját bővítések meghatározott eseteit fedik le. A 600 ms-os késleltetés vizsgálati feltétel, nem mért felhasználói késleltetés; a tesztek száma nem hibamentességi mutató. Nem készült összehasonlító munkaidő- vagy megtérülésmérés, és a diagramokból nem következik a teljes telepített átjárórendszer kompatibilitása.

A folyamatban az MI a forrásfeltárást, a formátumok közötti átvitelt, a megjelenítő módosítását és az ellenőrző eszközök elkészítését végezte. A szerző hozzájárulása a hiányzó összefüggések felismerése, a mikrokontrolleres határok kijelölése és a használat közben észlelt hibák pontosítása volt. Az eredményt az tette használhatóbbá, hogy a „legyen rendezettebb” igényt fokozatosan konkrét feltételekké alakították: ugyanazok a kapcsolatok maradjanak meg, a felirat ne takarja a következő lépést, és a törölt kanyar ne térjen vissza.

## Más projektekben is használható ellenőrzési minta

Egy hasonló feladathoz a következő rövid kérés adhat kiindulópontot. Ez az esettanulmány tanulságaiból készített új minta, nem történeti prompt:

```text
A dokumentáció és a forrás alapján készíts modultérképet.
Nevezd meg a forrásállapotot, és válaszd külön a jelenlegi működést a tervtől.
Minden kapcsolatnak legyen iránya, jelentése és visszakereshető forrása.
A kézi rendezés előtt és után ellenőrizd az elemek és kapcsolatok azonosságát.
A szerkesztőt gyors egymás utáni művelettel, az utolsó pont törlésével,
késői mentési válasszal, visszavonással és újratöltéssel is vizsgáld.
A rajz és a kód megváltoztatását külön végrehajtási lépésként kezeld.
```

A saját projektben ehhez kell hozzáadni a valódi végrehajtási határokat: mikrokontrollernél például a megszakítási környezetet, a memória tulajdonosát és a nyugtázás jelentését. Ettől lesz az ábra ellenőrizhető műszaki modell.

## Források és mellékletek

- [LikeC4 hivatalos dokumentáció](https://likec4.dev/) és [szerkesztők](https://likec4.dev/tooling/editors/): az átvett keretrendszer háttere.
- A három forrásbeszélgetés, a projekt architektúraábra-szabványa, a Structurizr-munkatér és a LikeC4-munkatér útmutatói, forrásai és mentett ellenőrzési jelentései. A bizonyítékok körét a mellékelt [anonimizált forrásjegyzék](data/forrasjegyzek.md) rögzíti; a belső elérési utak és beszélgetésazonosítók nem részei a publikálható kiadásnak.
- [Importjelentés](data/verification.json), [szekvenciajelentés](data/sequence-layout-checks.json), [történeti vonalvezetés](data/routing-quality.json) és [ismételt vonalvezetési ellenőrzés](data/current-routing-quality.json).
