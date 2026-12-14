# Anonimizált forrásjegyzék

A publikáció elkészítése nem indított új alkalmazás- vagy élő szinkrontesztet.

## Szerkezeti források

- [BME AUT MI esettanulmány sablon](https://bmeaut.github.io/snippets/snippets/1000_MIEsettanulmanySablon/), valamint ugyanennek a webhelynek a `gh-pages` ágán található eredeti Markdown: YAML-mezők, tanulságok, eredményhasználat, konkrét munkafolyamat, promptok és mellékletek.
- [Tessera](https://bmeaut.github.io/snippets/snippets/1015_Tessera/) és [konténerizált ROS környezet](https://bmeaut.github.io/snippets/snippets/1007_KontenerizacioROS/): konkrét hibák, emberi korrekciók és ellenőrzési eredmények bemutatása. A szöveg önálló megfogalmazás.
- A korábbi Service Monitor esettanulmány: első személyű magyar elbeszélés, saját és átvett funkciók megkülönböztetése, anonimizált magánhivatkozások, ellenőrzési korlátok.

## Fejlesztési bizonyítékok

| Állításcsoport | Ellenőrzött forrás és időbeli határ |
|---|---|
| Alkalmazásválasztás, tervezés | Az első fejlesztési beszélgetés induló munkafüzet-vizsgálata, a Kimai-terv és a kezdeti telepítés eredménye. A kétirányú szinkron későbbi bővítés volt. |
| Kezdeti import | Az első validációs és egyeztetési jelentés: 697 tétel, 554 átvett időzített munka, 194 ellenőrzendő tétel. A 194 részben átfed az 554-gyel. Az első import még explicit ismeretlen értékeket engedett; a végleges szabály aktív munka helyett javítandó tételt tart meg. |
| Javított munkafüzet | Későbbi egyeztetési jelentés: 824 tétel; 749 használható munka = 230 létrehozott + 19 módosított + 500 változatlan. 75 hiányos tétel; a használható munkák közül 17 dátumfigyelmeztetéses. Mind a 39 havi összesítés ellenőrizve. A később létrejövő vagy módosított élő adatokra ez a szám nem állít változatlanságot. |
| Számítás, naptár és import | A saját változat README-je és `docs/shift-accounting.md`; a hiányos, elavult kezdeti jelentést a későbbi dokumentációval és beszélgetési eredményekkel együtt értelmeztük. |
| Mobilgesztusok | Mindkét fejlesztési beszélgetés és a végleges naptárleírás: 390/700/1280 px, háromnapos és hétnapos nézet, egér és emulált érintés, natív rögzített időtengely. A korai mozgatás/méretezés funkciót a végleges érintéses szerkesztési modell váltotta fel. |
| Google-szinkron | `docs/google-calendar-sync.md`: külön választja a chatkapcsolatos korai próbát, a szerver saját OAuth-engedélyezése utáni élő aktiválást, a telefonos beviteli formátumot, a naptárak létrehozását és a privát fiókok korlátait. A tényleges fizikai telefonos teljes próba nincs igazolva. |
| Privát fiókok | A többfelhasználós megvalósítás és a végleges felület eredményei; `docs/shift-accounting.md` és `docs/shift-deployment.md`. Migrációkor 784 korábbi natív időbejegyzés, 36 Google-link és 11 munkahely szerepelt; ezek nem mind aktív kereseti munkasorok. |
| Utolsó szélesebb futás | A saját felület és fiókkezelés ellenőrzése: 189 célzott teszt / 779 állítás; 3714 egységteszt négy kihagyással; statikus, stílus-, sablon- és frontendellenőrzések, böngészős és kétlépcsős belépési próba. A végső commit nem futtatta újra ezeket. |
| Telepítés és mentés | `docs/shift-deployment.md`: külön alkalmazásszerver és Pi HTTPS-átjáró, `/kimai/` előtag, napi 03:00 Europe/Budapest mentés, 365 nap megőrzés, 40 táblás helyreállítási próba. |

## Forráskezelés és anonimizálás

A belső beszélgetésazonosítókat, gépcímeket, személyneveket, e-maileket, felhasználóneveket, eredeti munkahelyneveket, privát útvonalakat, fájlellenőrzőösszegeket és jövedelemösszesítéseket a nyilvános csomag nem tartalmazza. A privát jelentések és a magánadatokat mutató eredeti képernyőképek nincsenek mellékelve. Öt új képernyőkép készült a tényleges telepített felületről: a böngésző a naptár- és riportadatokat kitalált válaszokkal helyettesítette, a fióklistában a látható személyes mezők helyettesítő értékeket kaptak. A saját képkészítő böngészőben a nem GET kérések tiltva voltak; a szerkesztőből nem történt mentés. A képeken szereplő számok a mintaadatok egymással egyező összesítései, nem a történeti import mutatói. A sematikus ábra a dokumentált adatkapcsolatokat mutatja, valós felületképnek nem tekinthető.

A publikációs ellenőrzés a dokumentumszerkezetet, a számpéldát, a helyi hivatkozásokat, az anonimizálást, az olvasóváltozatot és a csomag épségét vizsgálja. Nem ismétli meg az alkalmazás korábbi elfogadási próbáit.
