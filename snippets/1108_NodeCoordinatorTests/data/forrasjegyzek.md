# Bizonyítékok és értelmezési határok

A futások a mellékelt ellenorzott-eredmenyek.json fájl runs objektumában azonosíthatók.

| Jelölés | Eredmény | Értelmezés |
|---|---|---|
| R1 | Coordinator 42/42, rendszer 34/34; soros terhelés 1280/1280 | A soros javítások és a CTS-t betartó terhelési profil |
| R2 | Rendszer 34/34 | A közös RF-mechanika külön forrásállapota |
| R3a és R3b | Teljes profil 33 siker / 1 hiba; célzott profil 8/8 | A hálózatfelismerés első teljes és végső célzott próbája |
| R4 | Coordinator 42/42, rendszer 38/38 | Bővített hálózatfelismerési profil |
| R5 | Csoport 5/5, unicast 7/7, teljes profil 35 siker / 3 hiba | A későbbi célzott sikerek mellett a teljes futás hibái is megmaradnak |
| R6 | Célzott fizikai profil 4/4, teljes fizikai profil 28/28; natív tesztek 124/124 | Újabb kulcs- és csoportszinkron-változat; eltérő katalógus, külön bizonyíték |

A recordedSerialPacketEvents mező soros megfigyelést számlál. A 0 értéket tartalmazó R5 exportokból teljes capture-lefedettség nem állapítható meg. R4 rendszerfelvétele 7006 csomageseményt tartalmaz; a visszajátszás ugyanennyi csomagot dekódolt. A vizsgált visszajátszó a sorrendet, a nyers adatrészletek lenyomatát és a dekódolt darabszámot ellenőrzi.

A fő minősítő pad valódi node és két coordinator közötti RF-forgalmat használt, PC-emulált gateway UART-tal. A szoftveres kontaktus- és szenzorinjektálás az ezeket feldolgozó logika bizonyítéka. A hardver elektromos és mechanikai működése külön elfogadási kör.

A takarítás a jelentésben szereplő előírt végállapotot jelenti. Egyes futások törölték a beállításokat és resident tesztfirmware-t hagytak az eszközökön. Az eredeti felhasználói konfiguráció visszaállítását és a teljes futás sikerét külön kell vizsgálni.

Az összesítő, a cikk és a három sematikus ábra publikálható. A privát forrásútvonalak, UID-k, capture-ök és EEPROM-mentések a tulajdonosi archívumban maradnak.

## Az újabb minősítés bizonyítékai

Az R6 két fizikai eredménye a megőrzött JSON-jelentésekből közvetlenül ellenőrzött darabszám és végrehajtási, lefedettségi, illetve helyreállítási státusz. A natív tesztek, a két packet replay és a 835 fájlos manifest ellenőrzése a tulajdonosi `docs/RESIDENT_HARDWARE_VALIDATION.md` dokumentumban rögzített eredmény. A forrástár ellenőrzött checkpointja `f1e457c`; a dokumentáció külön jelzi, hogy a commit nem járt a minősített binárisok újraépítésével.

Az R6 egy node és egy kiválasztott coordinator közötti valós RF-próba, PC-emulált gateway UART-tal. A teljes kísérlet első, külső coordinator által zavart futása és az elkülönített sikeres ismétlés külön megmaradt. A külső eszköz rádiójának és beállításainak visszaállítása külön dokumentált. Ez nem az eredeti harmadik coordinator eltérésének gyökérokelemzése.

Az R6 nem írja felül az R5 három hibáját, és eltérő katalógusa miatt nem bizonyítja azok esetenkénti javítását. Új firmware vagy megváltozott forrásfa új minősítést igényel.
