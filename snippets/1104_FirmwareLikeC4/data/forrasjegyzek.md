# Anonimizált forrásjegyzék és ellenőrzési határok

A publikálható kiadás általános szerepneveket használ: csomópont (node), koordinátor (coordinator), átjáró (gateway). Szervezeti nevek, termékazonosítók, személyes könyvtárak, belső domainek, repository-címek és beszélgetésazonosítók nem szerepelnek benne. A saját protokollok neveit és parancsneveit általános leírás helyettesíti.

## A történet forrásai

A dokumentációs és szerkesztőfejlesztési beszélgetések; a projekt architektúraábra-szabványa; a Structurizr- és LikeC4-munkatér használati, migrációs és változáskiemelési dokumentációja; a saját szerkesztőjavítások és tesztjeik forrása. A szerkezet három korábban elkészült, magyar MI-esettanulmány mintáját követi.

A források helyi munkafákat és nem commitolt változtatásokat is leírtak. A kiadvány ezért nem állítja, hogy egyetlen commit a teljes bemutatott állapotot azonosítja. A régebbi ábraszabvány még Structurizr-profilt használt; a LikeC4-munkatér külön környezetben élt. Az egyesített, repositoryba rendezett dokumentáció nem igazolt eredmény.

A nyilvános keretrendszerhivatkozások megmaradnak: [LikeC4 dokumentáció](https://likec4.dev/), [szerkesztők](https://likec4.dev/tooling/editors/). A vizsgált helyi bővítés LikeC4 1.60.0-ra és rögzített Node-futtatókörnyezetre épült; a saját módosítások nem jelentettek upstream elfogadást.

## Az ellenőrizhető mellékletek

- `data/verification.json`: történeti importjelentés. 36 szerkezeti nézet, 17 szekvencia, 247 eredeti kapcsolat és 121 kézi koordináta; üres eltéréslista.
- `data/sequence-layout-checks.json`: a 17 szekvenciára és 313 lépésre vonatkozó történeti ellenőrzés.
- `data/routing-quality.json`: 39 elrendezés történeti ellenőrzése, üres hibalista.
- `data/current-routing-quality.json`: az ismételt ellenőrzés. 39 elrendezés, 28 jelzés: 22 feliratpozíció, 5 idegen doboz metszése, 1 callback és közvetlen kapcsolat metszése. Elem- vagy kapcsolatazonossági hibát nem jelzett.
- `data/compact-layouts.json`: a tömörítési kör geometriai adatai.

A JSON-másolatok nézetazonosítói semleges neveket kaptak; a számértékeket és az ellenőrzések tartalmát nem módosították. Az eredeti belső azonosítók és a nyilvános nevek közötti megfeleltetés nem része a csomagnak.

## Az ábrák eredete

Az eredeti, céges feliratokat tartalmazó képernyőképek nem szerepelnek a publikálható csomagban. Az SVG-források és azok PNG-renderelései semleges feliratú új ábrák, generált fotó vagy képként szerkesztett eredeti screenshot nélkül.

| Ábra | Bizonyítékalap és határ |
|---|---|
| 1–2. | Két mentett vektormodell anonimizált exportja. Mindkét export megőrzi a 14 elem és 30 kapcsolat geometriáját, a dobozok helyét és a vonalvezetést. A fájlutak és termékspecifikus részletfeliratok kimaradnak; a modulcímkék általánosítottak. A két export nem a jelenlegi hibás elrendezés állítása. |
| 3–4. | A dokumentált feliratütközés és a külön soros javítás sematikus újrarajzolása. A szövegek általánosítottak, a képek nem pixelpontos rekonstrukciók és nem eredeti képernyőképek. |
| 5. | A hozzáadás, módosítás és törlési szellemkép szemléltetése. A megfigyelőkomponens kipróbálási javaslat, nem megvalósított firmware. |
| 6. | A dokumentált végpontfogók sematikus ábrája. A fogópontokat az eredeti szerkesztőben külön is ellenőrizték. |

## A tesztek és az új ellenőrzés határa

A forrásellenőrzéskor 9 változáskiemelési, 6 csatlakozási geometriai és 7 mentésvédelmi teszt sikerült. A modell három forrásfájlja érvényes volt. A böngészős ellenőrzés a két végpontfogó láthatóságát és a szekvencia két feliratának különállását vizsgálta. A teljes mentési, undo/redo és újratöltési integrációs kört ekkor nem futtatták újra.

A történeti mentési próba 600 ms-os késleltetett válaszokat használt eldobható tesztnézetben. Ez vizsgálati feltétel, nem mért használati késleltetés. A történeti firmware-tesztekhez tartozó eredeti nyers hardverjelentéseket a kiadványkészítés nem ellenőrizte újra; azok a beszélgetésben rögzített, adott fejlesztési állomásra érvényes eredmények.

Az anonimizálás a publikáció szövegét, mellékleteit és ábráit változtatta meg. A firmware és az eredeti fejlesztési munkatér nem módosult. Új hardverpróba vagy teljesítménymérés nem történt.
