---
layout: default
codename: ShiftAccounting
title: "Excel alapú munkaelszámolás átalakítása webalkalmazássá Codex segítségével"
tags: snippets mieset
authors: Béres Bálint
---

<style>
/* Hosszú inline azonosítók és fájlnevek tördelése a tanszéki sablonban. */
.main-content :not(pre) > code { overflow-wrap: anywhere; }
</style>

# Excel alapú munkaelszámolás átalakítása webalkalmazássá Codex segítségével

A fejlesztés célja a helyettesítéseket és munkadíjakat nyilvántartó Excel-munkafüzet kiváltása volt saját szerveren futó webalkalmazással. A táblázat munkahelyenként tárolta a kezdési és befejezési időpontot, az órabért, az EFO vagy Számla kategóriát, valamint a havi és éves összesítéseket. A cél az volt, hogy ezeket az adatokat naptárból is lehessen kezelni, a korábbi nyilvántartás megőrzésével.

Az OpenAI Codex alternatívákat keresett, megvizsgálta a munkafüzetet, megtervezte és módosította a Kimai alkalmazást, majd tesztekkel és böngészős próbákkal ellenőrizte a telepítést. A szerző választotta ki az alapalkalmazást, határozta meg az elszámolási szabályokat és jelezte a követelményektől eltérő működést. A létrejött alkalmazás magyar felületű, többfelhasználós munka- és keresetnyilvántartó, kétirányú Google Naptár-kapcsolattal.

A személyek, munkahelyek, fiókok, gépnevek és magánlinkek anonimizáltak. A pénzösszegeket tartalmazó példák kitaláltak; a rekord- és tesztszámok a fejlesztési ellenőrzésekből származnak. Az öt képernyőkép a tényleges alkalmazás felületét mutatja, böngészőben behelyettesített kitalált adatokkal; nem a magánadatbázis tartalmát. A promptok szerkesztett, esetenként összevont parafrázisok.

## Tanulságok

- **Az alkalmazás kiválasztása és a pontos megfelelőség két külön kérdés.** A Kimai biztosította az időnyilvántartási alapfunkciókat, de a munkafüzet riportjaihoz és a kétirányú naptárkapcsolathoz saját fejlesztés kellett. A kezdeti ajánlást a részletesebb követelmények alapján szűkíteni kellett.

- **Importnál az eltérést meg kell őrizni.** A hiányos munkahely, kategória vagy időpont ellenőrzést igényel; egy valószerűen kitöltött adat hibás keresetet is eredményezhet. A forráskoordináták és a független összesítések tették ellenőrizhetővé az átvételt.

- **A sikeres build nem igazolja az érintéses használhatóságot.** A görgetés, az időintervallum kijelölése és az esemény megnyitása egymással versengő mozdulatok. A háromnapos és teljes heti nézetet közös működésre kellett átállítani.

- **A naptárszinkron tartós állapotkezelési feladat.** Az események összerendelése, az ütközések és a törlések jelentése legalább olyan fontos, mint az API-hívások. A háttérben futó szerver saját Google-engedélyezést igényelt.

- **Az egyszerű felülethez következetes hozzáférés is kell.** A saját képernyőkből visszanyíló eredeti menük megtörték a munkafolyamatot. A végleges felületben a fiókkezelés is helyben marad, a magánadatok elkülönítését pedig a szerver ellenőrzi.

## Az eredmény használata

A Naptárban háromféle bejegyzés hozható létre: Helyettesítés, Szabadság és Általános esemény. Fizetett munkánál munkahelyet, időtartamot, egész forintban megadott órabért és EFO vagy Számla kategóriát kell választani. A szabadság és az általános esemény nem növeli a keresetet. A munkahelyekhez alapértelmezett órabér, kategória és szín rendelhető.

![Asztali heti naptár anonimizált mintaadatokkal](images/01.png)

*1. ábra. A tényleges heti naptár három kitalált munkahellyel. Az összegek és a bejegyzések szemléltető adatok.*

Az Összegzés és a Munkahelyek nézet havi, illetve éves bontást ad. Az XLSX-export összesítőket és részletes munkasorokat, a CSV szűrt részleteket tartalmaz. Az Import ellenőrzés a hiányos történeti adatokat őrzi, a Naptár ellenőrzés a Google-ből érkező bizonytalan bejegyzések és ütközések javítását segíti. Nyilvános regisztráció helyett az adminisztrátor hoz létre fiókokat.

Ez keresetnyilvántartó: a Számla kategória nem jelent jogszabály szerinti számlakiállítást, az EFO címke pedig nem végez adó- vagy járulékszámítást. A teljes saját telepítés és az eredeti munkafüzet magánadatokat tartalmaz, ezért a melléklet a publikálható leírást adja át.

## A munkafolyamat tanulságos részletei

### A Kimai alapalkalmazás testreszabása

Az első feladat megfelelő nyílt forrású naptár- és elszámolóalkalmazás kiválasztása volt. A Codex a munkafüzet alapján több időnyilvántartót összevetett, majd a Kimait javasolta. Az Apple és Google naptárkapcsolat pontosításakor kiderült, hogy a meglévő külsőnaptár-megjelenítés önmagában nem hoz létre elszámolható munkasorokat, és nem adja a kívánt kétirányú szerkesztést. Az első változatból ezért tudatosan kimaradt a külső szinkron.

```text
A munkafüzet működését alapul véve tervezz Kimai-adaptációt magyar
naptárral, munkahelyenkénti órabérrel és havi, illetve éves riportokkal.
A meglévő időnyilvántartási és hitelesítési alapot használd újra.
A Google Naptár integrációját az első változatból hagyd ki.
```

A saját változat Kimai 2.71.0-ra épült, Symfony, Doctrine és Twig háttérrel, FullCalendar naptárral és MariaDB adatbázissal. A natív munkaidő-bejegyzések maradtak az elszámolás alapjai. A munkahelyek mögötti ügyfél–projekt struktúrát az alkalmazás kezeli, így a felhasználónak ezt nem kell külön felépítenie.

| Terület | Meglévő Kimai-alap | Saját bővítés |
|---|---|---|
| Munkaidő | Időpontok, időtartamok és díjszámítás | Munkahelyre egyszerűsített szerkesztő, EFO és Számla, törölt munka kezelése |
| Naptár | Havi, heti és napi megjelenítés | Egységes érintéses mozdulatok, háromnapos keskeny nézet, szabadság és általános esemény |
| Kimutatás | Időnyilvántartási és exportalapok | A munkafüzethez igazodó havi és éves bontás, teljesített és teljes értékpárok |
| Import | Adatbázis és meglévő függőségek | Munkafüzet-felismerés, előnézet, forráskövetés, javítás és egyeztetés |
| Fiókok | Hitelesítés, jelszókezelés és kétlépcsős belépés | Saját felületbe illesztett fiókkezelés és felhasználónként privát munkahelyek |
| Külső naptár | A meglévő naptárképességek | Kétirányú Google-szinkron, párosítás, ütközéskezelés és háttérfeldolgozás |
| Telepítés | Konténerben futtatható alkalmazás | Tesztelt alkönyvtári elérés, saját mentési és helyreállítási folyamat |

### Az elszámolási szabályok pontosítása

A képletek átvétele mellett rögzíteni kellett a teljesített munka fogalmát, az éjszakába átnyúló bejegyzések kezelését és a múltbeli munkadíjak változtathatóságát.

A mentett munkadíj az eltelt idő és a bejegyzés saját órabérének szorzata, külön időtartam-kerekítés nélkül. Az órabér nemnegatív egész forint; a nulla érvényes érték. A képernyő egész forintot mutat, de az alapul szolgáló számítás pontossága megmarad. A munkahely alapdíjának későbbi módosítása nem írja át a már elmentett munkák díját.

A munka a befejezési időpont után automatikusan teljesítettnek számít. Az előtte álló vagy folyamatban lévő munka várható keresetként szerepel. A törölt bejegyzés megmarad, de nem növeli az órát, alkalomszámot vagy összeget. A havi besorolást a budapesti kezdődátum adja, ezért egy éjszakai munkát sem osztunk önkényesen két riporthónapra.

A használati tapasztalatok alapján a riportkövetelmények is pontosodtak. A fejléc Teljesített és Tervezett kártyái az aktuális budapesti hónapot mutatják. A történeti táblázatok ettől függetlenül szűrhetők. A havi és éves összesítőkben egy időszak egy sor: az EFO és Számla csoportok alatt az alkalom, óra és összeg cellái „teljesített / teljes” párokat mutatnak. A teljes tartalmazza a még tervezett munkát is. Ez utóbbi nem azonos a fejléc kizárólag tervezett értékével.

![Helyettesítés szerkesztője anonimizált mintaadatokkal](images/02.png)

*2. ábra. Munkahely, időpont, órabér és kategória a saját szerkesztőben. A nyolcórás munka és a 4000 Ft-os órabér kitalált példa; mentés nem történt.*

![Havi és éves összesítés kitalált adatokkal](images/03.png)

*3. ábra. Az Összegzés teljesített és teljes értékpárjai. A 241 000 Ft teljesített és 89 000 Ft tervezett mintaadat összege 330 000 Ft; egyik sem valós kereseti adat.*

### Történeti adatok átvétele és egyeztetése

A munkafüzet nem tiszta adatbázis volt. Tartalmazott hiányos bejegyzéseket, kitöltetlen munkahelyet vagy kategóriát, és olyan dátumokat is, amelyek nem egyeztek a munkalap nevével. A szerző az eltérések feltüntetését kérte, és kizárta a dátumok munkalapnév alapján történő automatikus kiegészítését.

```text
Az import minden forrástételt számoljon el. Őrizd meg a munkalap,
sor és blokk azonosítását. A hiányzó vagy ellentmondó adat kerüljön
ellenőrzésre; ne egészítsd ki feltételezéssel. Az időkből és órabérből
külön számold újra a havi összegeket, és vesd össze az átvett rekordokkal.
```

Az első import 697 forrástételt azonosított, és 554 időadatokkal rendelkező munkát vett át. Összesen 194 tétel igényelt ellenőrzést; ebben már átvett, de figyelmeztetéssel jelölt munkák is voltak. A 194 ezért nem adható hozzá az 554-hez a forrástételek számaként. A későbbi szabály szerint a hiányos munkahelyű vagy kategóriájú adatok csak javítás után kerülhetnek az aktív naptárba és az összegekbe.

Egy később átadott, javított munkafüzet külön egyeztetésen ment át a meglévő adatbázissal. Ekkor 824 forrástételből 749 aktív munkasor állt elő: 230 új, 19 módosított és 500 változatlan rekord. A 75 hiányos tétel ellenőrzésben maradt; további 17 használható munkához dátumfigyelmeztetés tartozott. A forrásból eltűnt vagy kiürített korábbi bejegyzéseket törölt történetként őrizték meg. Mind a 39 havi összesítés egyezett a független újraszámítással. Ezek az egyeztetéskori állapot számai, nem későbbi élő számlálók.

A megismételt, azonos fájlú import nem hoz létre másolatot és nem írja felül az utólagos szerkesztéseket. A fájl ellenőrzőösszege és a forráskoordináták adják az azonosságot. Egy megváltozott fájl viszont új importnak számít: az átfedő történet egyeztetést igényel, ahogy a javított munkafüzetnél is történt.

#### Egy műszak útja az Excel-sortól a havi riportig

Kitalált példa egy havi munkalaphoz. A 12. sor első blokkjában a „Minta rendelő” műszakja 08:00-tól 12:30-ig tart, kategóriája EFO, órabére 4 000 Ft. Az időpontokból kézzel is kiszámolható a díj: 4,5 óra × 4 000 Ft = **18 000 Ft**.

| Ellenőrzés | Várt eredmény ebben az egyetlen sort tartalmazó példában |
|---|---|
| Első import és a befejezett műszak megnyitása | Egy aktív műszak, 4,5 óra, 18 000 Ft mentett díj |
| Havi EFO-összesítő | Egy alkalom, 4,5 óra, 18 000 Ft. A kézi kontrollhoz képest az eltérés 0 Ft. |
| Ugyanannak a fájlnak az ismételt importja ugyanabba a fiókba | Nulla új műszak. A havi összeg továbbra is 18 000 Ft. |

A valódi ellenőrzésben **749 aktív munkasort** egyeztettek **39 havi összesítéssel**. A későbbi fiókmigráció más kérdésre válaszolt: mind a **784 korábbi natív időbejegyzés** megmaradt-e a jogosultságok átalakítása után.

### A mobilnaptár hibája közös működést igényelt

A keskeny képernyőn megjelenő teljes hét nehezen volt használható. A szerző három látható napot és vízszintes görgetést kért. Az első módosítások után újabb hibák váltak láthatóvá: a húzás eseménylétrehozást indíthatott, az időoszlop lemaradhatott a rácsról, a fejléc és a napok eltérően mozoghattak, az események pedig átlátszottak az oldalsó oszlopon.

```text
A keskeny és a teljes heti nézet ugyanazt a görgetési modellt használja.
Rövid tartás utáni húzás görgessen bármely irányba. Fél másodpercnyi
nyomva tartás után a függőleges húzás időintervallumot jelöljön ki.
Egyszerű érintés csak felengedéskor nyissa meg a szerkesztőt.
```

A javítás végül közös, natívan rögzített időoszlopra és egyetlen vízszintes görgetési forrásra épült. A fejléc és az egész napos sor együtt követi a naptár törzsét. Az időtengely tömör háttere eltakarja a mögötte elhaladó eseményeket. A heti és napi nézetben a hosszú tartás utáni kijelölés 15 perces pontosságot ad; a rövid húzás görget. A meglévő esemény húzása is görget, a dátumait az eseményre koppintva lehet szerkeszteni.

Az egyes vizuális hibák javítása más nézetekben további eltéréseket hagyott fenn. A szerző visszajelzései alapján ezért a háromnapos és a teljes heti nézet működését egységesítették. A böngészős ellenőrzések 390, 700 és 1280 képpontos szélességet, egér- és emulált érintéses mozdulatokat, megszakított kijelölést és átméretezést is lefedtek.

![Háromnapos mobilnaptár kitalált bejegyzésekkel](images/04.png)

*4. ábra. A heti naptár kivágata 390 képpont széles böngészőben: három látható nap és rögzített időtengely. Emulált mobilnézet, nem fizikai telefon képernyőképe.*

### Kétirányú Google Naptár kapcsolat

A következő igény az volt, hogy telefonról, a megszokott naptáralkalmazásból is lehessen munkát rögzíteni. Az integráció Google-naptárakhoz kapcsolódik; Apple Naptárból is használható, ha az esemény a csatlakoztatott Google-naptárba kerül. Az iCloudban tárolt eseményeket ez a megoldás nem szinkronizálja.

A telefonos bevitel fokozatosan egyszerűsödött. A korai terv látható, strukturált leírásblokkot használt, de ez túl sok technikai részletet tett a felhasználó által rögzített eseménybe. A végleges alapformátumban a cím a munkahely neve, a megjegyzés első sora a kategória és az órabér. Az alábbi kitalált példa nyolc órát és 32 000 Ft várható munkadíjat jelent, ha új munkaként felismerhető:

```text
Naptár: Helyettesítések
Cím: Munkahely A
Munkaidő: 08:00–16:00
Megjegyzés: EFO, 4000
```

Új munkánál a hiányzó kategóriát és órabért a munkahely beállításai pótolhatják. Már összekapcsolt rekordnál a mentett díj marad érvényben. A bizonytalan munkahely, hibás órabér vagy nem értelmezhető időpont ellenőrzésre kerül. A külön Szabadság naptár egész és résznapos távollétet is fogad; ezek nem érintik a keresetet.

| Művelet | Az adatok útja |
|---|---|
| Importálás | Excel → importellenőrzés → Kimai → privát MariaDB |
| Kézi szerkesztés | Böngésző → HTTPS-átjáró → Kimai ↔ privát MariaDB |
| Naptári változás | Kimai ↔ percenként futó szinkron ↔ kijelölt Google-naptárak ↔ telefonos naptár |

*Az adatút sematikus ábrája. A telefon és a Google közötti frissítés külön késést adhat a szerver percenkénti feldolgozásához.*

A szinkron minden összekapcsolt eseményhez megőrzi az utolsó közös állapotot. Külön mezők módosításai összevezethetők; ugyanannak a mezőnek az eltérő módosítása ellenőrzést kér. A Google-verzióazonosítóval védett írás megelőzi, hogy egy közben érkezett módosítást észrevétlenül felülírjon a rendszer. Tartós összerendelések és törlési jelölések akadályozzák meg a duplikálást és a törölt események újraéledését.

A törlés jelentését külön rögzítették: egy Google-ből törölt fizetett esemény a helyi munkát töröltként jelöli, megőrizve a történetet. A helyi rekord törlése eltávolítja a kapcsolt Google-eseményt. A helyi munka lemondása viszont megtartja a naptáreseményt, törölt jelöléssel és kereset nélkül.

Az első élő próbák a chat naptárkapcsolatával futottak, ami még nem bizonyította az önálló szerveres működést. Saját OAuth-kliens és felhasználói jóváhagyás után a szerver időzítője külön is igazolta a kétirányú átvitelt és a tokenfrissítést. A próbák létrehozást, módosítást, törlést, ütközést és ismétlődő eseményeket is vizsgáltak; a megjelölt teszteseményeket eltávolították. Ez nem azonos egy fizikai telefonon végzett teljes elfogadási próbával.

A kapcsolat első engedélyezéskor létrehozza vagy újrahasználja a saját Helyettesítések és Szabadság naptárat, meglévő választásokat nem cserél le. Új engedély megadása után az alkalmazás ismételt csatlakoztatása is kellett: az engedélykérő képernyő módosítása nem bővítette a régi tokent. Az OAuth-alkalmazás a szerző döntése alapján Testing állapotban maradt, ezért ennél a naptárhozzáférésnél továbbra is körülbelül hétnaponta újraengedélyezés szükséges. Ez nem a Kimai-bejelentkezés lejárata. [Google tokenlejárati dokumentáció](https://developers.google.com/identity/protocols/oauth2#expiration).

### Privát fiókok és egységes felület

Az első változat egyetlen felhasználó munkafolyamatára készült. A többfelhasználós változat követelménye a munkahelyek és alapórabérek felhasználónkénti elkülönítése volt. Két ember használhat azonos munkahelynevet eltérő díjjal, egymás adatainak megismerése nélkül.

```text
A munkahelyek, órabérek, munkák, riportok, importok és Google-kapcsolatok
legyenek felhasználónként privátak. A meglévő adatokat és naptárkapcsolatokat
őrizd meg. Másik felhasználó rekordazonosítójával se lehessen hozzáférni
az adatokhoz. A régi felület és API se kerülhesse meg ezeket a szabályokat.
```

A migráció explicit tulajdonost rendelt a munkahelyekhez. Bizonytalan tulajdonlás esetén megáll, és kizárja az önkényes fiókhozzárendelést. A riportok, exportok, importok és naptárfelismerés ugyanennek a tulajdonosnak az adataiból dolgoznak. Az adminisztrátori szerep fiókkezelésre jogosít; a saját elszámolási nézete ettől még nem válik mások adatainak közös nézetévé. A szerver üzemeltetőjének adatbázis-hozzáférése külön jogosultság.

A szerző jelezte, hogy a Felhasználók gomb az eredeti Kimai-felületre irányított, amelyből a visszatérés nehézkes volt. A végleges változatban a Profil, a Felhasználók, a jelszócsere és a kétlépcsős hitelesítés beállítása is ugyanabban a felületben marad. Az eredeti üzleti képernyők és API-k webes hozzáférése le van tiltva; a régi menük és böngészős csomagok eltávolítása nem puszta CSS-elrejtés.

A háttérben megmaradt a Kimai jelszókezelése, munkamenete, CSRF-védelme és kétlépcsős hitelesítése. A letiltott felhasználó munkamenetét a rendszer elutasítja, szinkronját kihagyja. Egy Google-fiók és a hozzá lefoglalt naptárak nem rendelhetők automatikusan másik alkalmazásfiókhoz. A végső átadásnál a meglévő adatgazda közönséges felhasználó lett, a fiókkezeléshez pedig külön, üres adminisztrátori fiók készült.

![Integrált felhasználókezelés anonimizált fiókokkal](images/05.png)

*5. ábra. A fiókkezelés ugyanabban a felületben marad. A felhasználónevek, megjelenített nevek és e-mail-címek kitalált helyettesítők.*

### Telepítés és fenntartható fejlesztés

Az eredeti telepítési terv Raspberry Pi-t jelölt ki az alkalmazás számára, de a tárhelyvizsgálat alapján ott csak a meglévő HTTPS-átjáró maradt. Az alkalmazás és saját MariaDB adatbázisa egy másik szerver elkülönített Docker Compose projektjében futott. A Pi-re telepített ARM64 alkalmazás ezért nem része az igazolt eredménynek.

A meglévő domain alatti `/kimai/` útvonal külön fejlesztési feladat lett, mert a Kimai alaptelepítése nem támogatja az alkönyvtári kiszolgálást. Az alkalmazásnak, az eszközfájloknak, az átirányításoknak és a sütiknek is követniük kellett az előtagot. A böngészős próbák ezért a tényleges HTTPS-átjárón keresztül futottak.

A gyakori felületi módosítások lassú ellenőrzése miatt a szerző a fejlesztési ciklus felülvizsgálatát kérte. A javítás a Docker függőségi rétegeinek újrahasznosítása, az összetartozó módosítások összevonása és a változásnak megfelelő ellenőrzés lett. Egy elrendezésjavítás célzott buildet és böngészős próbát igényelt; a közös háttérlogika vagy adatbázis módosítása szélesebb regressziós ellenőrzést. Sebességjavulásra nem készült összehasonlító időmérés.

A napi adatbázismentés budapesti idő szerint 03:00-kor fut, 365 naptári nap megőrzésével. A visszatöltési próba 40 táblát állított helyre külön adatbázisba. A Google-tokenekhez szükséges titkosítási kulcsot az adatbázismentéstől külön is meg kell őrizni. Régi mentés visszatöltése után a szinkront előbb egyeztetni kell: a Google felé korábban elküldött változások nem vonhatók vissza pusztán a helyi adatbázis helyreállításával.

## Ellenőrzött eredmények és korlátok

| Ellenőrzés | Dokumentált eredmény |
|---|---|
| Első történeti import | A nyers időkből és díjakból számolt kontrollok és az átvett adatok havi összegei egyeztek; ismétléskor nem keletkezett másolat. |
| Javított munkafüzet | 749 aktív munkasor, 39 havi összesítés egyeztetve; 75 hiányos tétel külön, 17 használható munka dátumfigyelmeztetéssel. |
| Mobilnaptár | Keskeny és teljes heti nézet, rögzített időoszlop, egér és emulált érintés, hosszú tartás, megszakítás és átméretezés ellenőrizve. |
| Google-kapcsolat | Önálló szerveres kétirányú átvitel, tokenfrissítés, naptárlétrehozás, javítás, ütközés és törlés élő próbái sikerültek; tesztadatok takarítása ellenőrizve. |
| Privát fiókok | Másik felhasználó rekordazonosítójával végzett hozzáférési próbák, migráció és visszaállítás ellenőrizve. A migráció 784 korábbi natív időbejegyzést és 36 Google-eseménykapcsolatot őrzött meg; ez más számlálási kör, mint a 749 aktív munka. |
| Utolsó felületi és fiókkezelési ellenőrzés | 189 célzott teszt, továbbá 3714 tesztet tartalmazó egységteszt-futás négy kihagyással sikeresen lezárult. Statikus, stílus-, sablon- és frontendellenőrzések, asztali és mobil böngészős próbák is készültek. |
| Mentés | Napi ütemezés és megőrzés ellenőrizve; külön adatbázisba végzett visszaállítás sikerült. |

A tesztszámok a saját változások mellett az átvett Kimai tesztjeit is tartalmazzák, és külön fejlesztési állomásokhoz tartoznak; nem adhatók össze független tesztesetekként. A teljes adatbázisséma-összevetés korábbról meglevő upstream eltéréseket jelzett, miközben az objektumleképezés és a célzott migrációellenőrzés sikerült. A kezdeti teljes upstream frontend-lint hibái szintén külön szerepeltek a saját felület sikeres ellenőrzésétől; a végleges, csökkentett frontend külön lintet és buildet kapott.

A fejlesztés működő telepítést és ellenőrzött adatátvételt eredményezett. A két nap eseményeiből azonban nem következik több hónapos üzembiztonság, fizikai telefonon mért végponttól végpontig frissítési idő vagy számszerűsített munkaidő-megtakarítás. A Testing mód miatti újraengedélyezés továbbra is része a használatnak.

A megőrzött üzemellenőrzésen az adatbázis egészséges volt, az alkalmazáskonténer helyi HTTP-próbája viszont 403-at kapott. A 403 hitelesítési vagy hozzáférési szabály következménye is lehet; önmagában nem bizonyít alkalmazáshibát. A `f1fee7a` forrásverzióhoz tartozó dokumentáció ellenőrzése mellett az ismételt közvetlen SSH-kapcsolat továbbra is időtúllépéssel zárult, ezért az élő telepítés új állapota nem volt igazolható. A bejelentkezett felületen végzett új műszakszerkesztés, annak naptári visszaellenőrzése és a szolgáltatás állapotát helyesen jelző próba még nyitott ellenőrzés.

## Források és anonimizált hivatkozások

- [BME AUT MI esettanulmány sablon](https://bmeaut.github.io/snippets/snippets/1000_MIEsettanulmanySablon/) — a tanulságokat előre helyező szerkezet és a részletes munkafolyamat bemutatásának mintája.

- [Kimai](https://github.com/kimai/kimai) és [naptárdokumentáció](https://www.kimai.org/documentation/calendar.html) — az alapalkalmazás és az átvett naptárképességek.

- [Google OAuth tokenlejárat](https://developers.google.com/identity/protocols/oauth2#expiration), [inkrementális szinkron](https://developers.google.com/workspace/calendar/api/guides/sync) és [feltételes módosítás](https://developers.google.com/workspace/calendar/api/guides/version-resources) — a külső szolgáltatás működési keretei.

- A két fejlesztési beszélgetés, az importegyeztetések, valamint a saját változat `README.md`, `docs/shift-accounting.md`, `docs/google-calendar-sync.md` és `docs/shift-deployment.md` dokumentumai. A publikálható ellenőrzési összefoglaló a mellékelt forrásjegyzékben található.

- Alkalmazás — anonimizált helyettesítő: `https://accounting.example.invalid/kimai/`.

- Saját forrásváltozat — anonimizált helyettesítő: `https://git.example.invalid/team/shift-accounting`.

[Anonimizált forrásjegyzék](data/forrasjegyzek.md)
