---
layout: default
codename: ServiceMonitor
title: "Otthoni szerverek és szolgáltatások felügyelete Codex segítségével"
tags: snippets mieset
authors: Béres Bálint
---

<style>
/* Hosszú inline azonosítók és fájlnevek tördelése a tanszéki sablonban. */
.main-content :not(pre) > code { overflow-wrap: anywhere; }
</style>

# Otthoni szerverek és szolgáltatások felügyelete Codex segítségével

A fejlesztés célja az otthoni szerverek és szolgáltatásaik webes felügyelete, valamint a gépek ébresztésének és felfüggesztésének vezérlése volt. A használaton kívüli szerverek felfüggesztett állapotba kerülnek, ébresztésük Wake-on-LAN segítségével történik. A monitor egy folyamatosan működő Raspberry Pi gépen fut, ezért a szerverek felfüggesztett állapotában is elérhető.

A létrejött monitor három számítógép, négy router és egy Tapo P115 okoskonnektor felügyeletét biztosítja. Az OpenAI Codex a megoldások felmérését, az UpSnap testreszabását, a telepítést és az ellenőrzést végezte. A szerző választotta ki az alapalkalmazást, határozta meg a hozzáférési szabályokat és pontosította a működési követelményeket. A fejlesztés központi követelménye a megjelenített állapot ellenőrizhetősége volt.

## Tanulságok

- **Az állapotjelzés útját a képernyőig kell követni.** A tárolószerver válaszolt a monitor SSH-próbájára, a felületen mégis offline maradt. A Pi megtelt lemezén az SQLite nem tudta elmenteni a friss választ. A helyfelszabadítás után az ellenőrzés a kijelzett állapot helyreállását is igazolta.
- **A gép és szolgáltatásai elérhetőségét külön kell ellenőrizni.** Egy sikeres ébresztés után külön ellenőrzés mutatta meg, hogy a webalkalmazás válaszol-e már.
- **A hiányzó mérésnek saját jelölés kell.** A terhelésnél a `0%` érvényes mérés, a `—` hiányzó adat. A [két mintakártyát és négy tesztet tartalmazó példával](examples/README.md) ez a különbség helyben is kipróbálható.

A gépnevek, IP- és MAC-címek, felhasználónevek és magánlinkek anonimizáltak. A `192.0.2.x` címek és az `example.invalid` domainek helyettesítők. A tíz kép a működő alkalmazás fejlődését mutatja, a mért értékek és állapotjelzések megőrzésével. A szolgáltatásnézet és számlálói a három bemutatott webalkalmazásra korlátozódnak. Az alábbi promptok az eredeti kérések szerkesztett, esetenként összevont parafrázisai.

## Az eredmény használata

A telepített Monitorban a jogosult felhasználó megnyithatja a számítógép sorát, ellenőrizheti a gép és szolgáltatásai állapotát, majd elindíthatja az engedélyezett ébresztési vagy felfüggesztési műveletet. A művelet eredményét a készültségi jelzés és a friss erőforrásadatok mutatják.

A [GPU-adatkezelési példát](examples/README.md) Python 3.8 vagy újabb környezetben, külön csomag telepítése nélkül lehet kipróbálni. A tanulmány `examples` könyvtárában futtassuk a két parancsot. Az első a mintaadatokból megjeleníthető értékeket készít, a második a négy ellenőrzést futtatja.

```sh
python3 -B gpu_summary.py < gpu-sample.json
python3 -B -m unittest -v test_gpu_summary.py
```

Az első GPU terhelése `0%`, a másodiké `—`. A [részletes használati útmutató](examples/README.md) megadja a mezők jelentését és mértékegységeit.

## A munkafolyamat tanulságos részletei

### Az UpSnap alapalkalmazás és a kiegészítések

Két nagyobb gépet és az állandóan működő átjárót kellett egy helyről áttekinteni. A számítási szerveren többek között MLflow, az eredmények és kísérletek nyilvántartását segítő alkalmazás futott. A másik gép tárolási feladatokat látott el. A Pi a webes belépési pontot és további alkalmazásokat biztosította.

A szerző először a GitHubon elérhető megoldások összehasonlítását kérte. A választott alap az [UpSnap](https://github.com/seriousm4x/UpSnap) lett. A Go, PocketBase és SvelteKit alapú alkalmazás már biztosított Wake-on-LAN funkciót és gépenkénti jogosultságkezelést. A módosítások az eredeti projekt külön karbantartott másolatában, saját forkban készültek. Így a telepített változat és az upstream projekthez képest végzett módosítások követhetők maradtak.

Az [UpSnap 5.7.2](https://github.com/seriousm4x/UpSnap/blob/5.7.2/README.md) változatára épülő saját fork az alábbi képességekkel bővítette az eredeti alkalmazást:

| Terület | Átvett UpSnap-képesség | Saját bővítés |
|---|---|---|
| Gépvezérlés | Wake-on-LAN, konfigurálható leállítóparancs, elérhetőségpróba | SSH-kész állapotig követett ébresztés, külön felfüggesztési próba, UEFI-alapú OS-váltás |
| Felület | Eszközszerkesztés és témák | Lenyitható sorok, névszerkesztő, három eszközszakasz, szolgáltatásnézet |
| Hozzáférés | Felhasználók és gépenkénti jogosultságok | WebAuthn-passkey, hálózathoz kötött monitorjelszó, külön SSH-belépést kérő terminál |
| Megfigyelés | Eszközfelügyeleti alap | Élő Linux-erőforrások és GPU-adatok, HTTP-szolgáltatáspróbák, P115-mérések és fogyasztástörténet |
| Routerek | A meglévő hitelesítési alap | Korlátozott SSH-vezérlők, diagnosztika, hardverfüggő Wi-Fi/LED/LCD-kapcsolók |
| Telepítés | Docker- és reverse proxy dokumentáció | Pi-alapú integráció, útvonalak, korlátozott kulcsok és naplómegőrzés |

```text
Vizsgáld meg a GitHubon elérhető megoldásokat két, SSH-n elérhető
szerver állapotának figyelésére és Wake-on-LAN alapú vezérlésére.
A kiválasztott alkalmazást a folyamatosan működő átjárón szeretném
hosztolni, a https://monitor.example.invalid/monitor/ útvonalon.
```

A Docker Compose és nginx alapú telepítésben a Pi fogadja a HTTPS-kéréseket, és a `/monitor/` útvonalat az UpSnaphez továbbítja. A gépekhez SSH-n, a szolgáltatásokhoz időzített gyűjtőn keresztül kapcsolódik. A kezdeti adatút így épült fel:

| Adatút | A kérés vagy az eredmény útja |
|---|---|
| Gépek felügyelete | Böngésző → HTTPS-átjáró a Pi-n → hitelesített UpSnap → számítási szerver, tárolószerver vagy a Pi saját erőforrásai |
| Szolgáltatásállapot | A Pi időzített ellenőrzője → webalkalmazások. A próba eredménye → állapotfájl → UpSnap |

### Az ébresztés és a felfüggesztés állapotának követése

Az első próbákon a felület két aktív gépet mutatott, miközben az egyik nem volt használható, és a gombnyomások után sem látszott megfelelő változás. Ez tette világossá, hogy a parancs elküldése és a kívánt állapot elérése két külön esemény.

```text
A gombok kövessék az állapotváltást. Ébresztés után addig maradjon
folyamatban a művelet, amíg az SSH-elérés működőképessé válik.
Felfüggesztés után a felület várja meg az elérhetőség megszűnését.
A működést a tárolószerveren végzett próbával is ellenőrizd.
```

A Codex hibát talált a kliens válaszkezelésében: a kód az eszköz szöveges állapotát HTTP-státuszkóddal hasonlította össze. A javítás elválasztotta a kérés sikerét a visszakapott gépállapottól. Ehhez azonban meg kellett határozni a befejezés feltételét is.

Ébresztéskor a monitor „folyamatban” állapotot tart fenn, amíg a korlátozott SSH-ellenőrzés sikerrel nem jár. A felfüggesztés követése külön, ICMP-alapú pingpróbát használ, hogy az SSH-szolgáltatás leállása önmagában ne jelentse a művelet végét. A hálózati válasz megszűnése ugyanakkor nem bizonyítja közvetlenül az operációs rendszer alvó állapotát: kikapcsolás vagy hálózati hiba is adhat ilyen eredményt. A felület ezért a megfigyelhető elérhetőséget követi.

A diagnosztika egyik fontos részlete volt, hogy a használt SSH-aliasokhoz ébresztést indító parancs tartozhatott. Az ellenőrzés ezért közvetlen címet használt, és letiltotta a `ProxyCommand` végrehajtását. Így maga a megfigyelés nem ébresztette fel a vizsgált gépet. A felület állapotkövetését böngészőfrissítés nélkül végrehajtott ébresztési és felfüggesztési ciklussal ellenőrizték.

### Téves offline jelzés a monitor betelt tárhelye miatt

A kezdeti javítás után a monitor ismét offline állapotot jelzett egy elérhető tárolószervernél. A vizsgálat ezért a monitor adatgyűjtési, tárolási és megjelenítési folyamatára is kiterjedt.

```text
A monitor offline állapotot jelez a tárolószervernél, miközben
a gép online van. Vizsgáld meg, mi okozza az eltérést.
```

A Codex először ébresztést nem indító, közvetlen SSH-kapcsolattal ellenőrizte a gépet. Ezután a Pi felől, a monitor korlátozott kulcsával végzett próbát vetette össze a monitorban tárolt és megjelenített állapottal.

| Ellenőrzés | A korábbi vizsgálatban kapott eredmény | Mit jelentett? |
|---|---|---|
| Közvetlen SSH a megfigyelt géphez | A kapcsolat működött. | A gép az ellenőrzött útvonalon elérhető volt. |
| A monitor korlátozott SSH-próbája | Visszatért az elvárt készültségi jelzés. | A monitor saját ellenőrzési útvonala is eljutott a gépig. |
| A monitorban tárolt és megjelenített állapot | Továbbra is offline maradt. | A sikeres próba és a felület állapota eltért; a megfigyelt gép mellett a monitor belső működését is vizsgálni kellett. |
| Pi-tárhely és alkalmazásnapló | A gyökérfájlrendszer 100%-os telítettsége és adatbázisírási hiba látszott. | Az új állapot mentése akadályba ütközött. |
| Helyfelszabadítás utáni ellenőrzés | A monitor újra el tudta menteni a gép aktuális állapotát. | A helyreállítást az adatút végén, a monitorban is vissza lehetett igazolni. |

Az alkalmazásnapló vizsgálatakor az alábbi hibaüzenet jelent meg:

```text
database or disk is full (13)
```

A PocketBase mögötti SQLite nem tudta menteni a friss állapotot. A gép válaszolt, de az eredmény az adatbázisírásnál elakadt. A helyfelszabadítás után az új állapot már a monitorban is megjelent.

A szerző külön tárhelyfelmérést kért, és a törlést az előzetesen kijelölt elemekre korlátozta. A mintegy 421 MiB-os takarítás megőrizte a Docker-visszaállítási képeket; a naplók növekedését korlátos Docker-naplózással és journald-megőrzéssel szabályozták.

A hiba elkülönítette a felügyeleti folyamat négy feltételét: a gép válaszát, az adatgyűjtést, a mentést és a friss kijelzést. Az új funkciók elfogadási feltételei ezeket külön kezelték.

### A felület kialakítása használati visszajelzésekből

A felület több iterációban készült el. A szerző visszafogott megjelenést kért, és képernyőképekkel dokumentálta az IP-címek igazítási hibáit, az eltérő kártyamagasságokat és a túlzott üres területeket. A képek konkrét, ellenőrizhető támpontot adtak a javításhoz.

```text
A gépeket lenyitható sorokban jelenítsd meg. Az összecsukott sorban
látszódjon a név, az IP-cím, az állapot és a tömör erőforrásadat.
A gépvezérlők közül csak az ébresztés vagy felfüggesztés maradjon itt;
az újraindítás a részletes nézetbe kerüljön.
```

Az átalakított sorok azonos oszlopokba rendezik az adatokat, így a különböző hosszúságú nevek és állapotszövegek nem tolják el a címeket. A részletekben szerkeszthető a gép neve, elérhető az újraindítás, és megjelennek az adott géphez tartozó szolgáltatások. A Pi nem kapott ébresztés- vagy felfüggesztésvezérlést; újraindítása csak a részletekből kezdeményezhető.

![Anonimizált gépáttekintés](images/01.png)

*1. ábra. A gépsorok korai változata. A tárolószerver offline jelzést kapott; az erőforrásértékek helyén vonalak láthatók.*

A Frissítés kizárólag adatlekérést végez, az Újraindítás külön, megerősített művelet. A Codex ezt böngészőben is ellenőrizte. Ez a megkülönböztetés később az OS-választónál és a routerkapcsolóknál is megmaradt: egy információs gomb nem indíthat gépvezérlést.

### Gépek és szolgáltatások külön ellenőrzése

A működő SSH még nem jelenti azt, hogy az adott webalkalmazás is elérhető. A követelmény ezért külön szolgáltatásfület és az egyes gépekhez rendelt szolgáltatások megjelenítését is előírta.

A bemutatott három ellenőrzés a Firefly III, az MLflow és az UpSnap HTTP-elérhetőségét követi. A Pi időzített gyűjtője 30 másodpercenként frissíti az eredményeket. A gyűjtő egy állapotfájlt cserél le, amelyet a monitor olvas. Így az ellenőrzés böngésző nélkül is működik, és a webalkalmazásnak nincs szüksége közvetlen Docker-vezérlésre.

![Anonimizált szolgáltatásnézet](images/02.png)

*2. ábra. A szolgáltatásfül elemei: egységes kártyák, kattintható nevek, válaszkód és ellenőrzési idő.*

A HTTP-próba elérhetőséget és válaszkódot igazol, nem az alkalmazás belső funkcióinak helyességét. Egy bejelentkezési oldalra átirányító válasz ezért elfogadható lehet. Az elavult állapotfájl külön jelzést kap; egy régi siker nem maradhat korlátlanul friss eredmény.

### Élő erőforrásadatok és GPU diagnosztika

A következő fejlesztési feladat kis erőforrásigényű CPU-, memória- és lemezfigyelés kialakítása volt. A Codex Python-gyűjtőt készített, amely korlátozott SSH-műveleten keresztül olvassa a Linux rendszeradatait. Online gépeknél a böngésző 15 másodpercenként kér új értéket. A backend ugyanennyi ideig megosztott memóriagyorsítótárat használ, hogy több megnyitott nézet ne végezzen feleslegesen azonos gyűjtést.

Az új gyűjtő az NVIDIA eszközöknél az [nvidia-smi](https://docs.nvidia.com/deploy/nvidia-smi/index.html) adatait használja, legfeljebb két másodperces várakozással. Más meghajtók esetén a rendszer által elérhetővé tett számlálókból dolgozik. A számítási gép RTX 3090 kártyájáról terhelés, VRAM-használat, hőmérséklet és teljesítményfelvétel érkezett. A tárolószerver Nouveau meghajtója csak hőmérsékletet adott; a többi érték hiányzó maradt. A Pi nem kapott üres GPU-panelt.

![GPU diagnosztika](images/03.png)

*3. ábra. GPU-diagnosztika. Pillanatnyi adatok, nem teljesítmény- vagy energiahatékonysági összehasonlítás.*

![Mobil erőforrásnézet](images/04.png)

*4. ábra. Az erőforrásnézet 390 képpontos mobilnézetben, vízszintes görgetés nélkül.*

A Linux-erőforrásnézet élő pillanatkép, történeti idősor nélkül. Offline vagy állapotváltó gépet nem keres meg új mérésért; a korábbi érték elavult jelzést kap. A hiányzó GPU-számláló nem rejti el a többi használható mérést. A későbbi energiafigyelés ettől külön adatsort tárol.

### A hitelesítés és a hálózati hozzáférés szabályai

Az Apple Jelszavak használatára vonatkozó eredeti kérés OAuth2-alapú belépést nevezett meg. A pontosítás során kiderült, hogy a kívánt funkció a Touch ID vagy Face ID segítségével feloldható passkey, nem a „Sign in with Apple” identitásszolgáltatás. Ez a különbség meghatározta a megvalósítást: a rendszer WebAuthn-alapú hitelesítést kapott.

```text
A passkey-alapú bejelentkezés kívülről is legyen használható,
a jelszavas bejelentkezés viszont csak LAN- vagy VPN-kapcsolaton
keresztül legyen engedélyezett.
```

A publikus felület ezért passkey-belépést kínál, míg a jelszavas és helyreállítási végpontokat a backend hálózati szabályhoz köti. A mezők elrejtése önmagában nem lenne elég: közvetlen API-kéréssel is meg kell akadályozni a tiltott belépést. A reverse proxy által továbbított klienscímet csak meghatározott, megbízható proxytól fogadja el a rendszer.

A passkey-regisztrációt és belépést virtuális böngészős hitelesítővel ellenőrizték, az ismételt válasz elutasításával és a felhasználói ellenőrzés követelményével együtt. Az Apple Jelszavak tényleges regisztrációja a saját eszköz rendszerablakában történik. A szerver csak nyilvános kulcsot és metaadatot tárol, biometrikus adatot és privát kulcsot nem.

Az upstream UpSnap a nyilvános elérést kockázatosnak tekinti a parancsvégrehajtási lehetőségek miatt. A saját telepítésben a korlátozott SSH-műveletek, a jogosultságok és a hálózati hitelesítési szabályok ennek a konkrét használatnak a védelmét szolgálják; nem helyettesítenek egy független biztonsági auditot.

### Böngészős SSH terminál a felügyelet mellett

A diagnosztika bővítését a webes felületről indítható SSH-terminál követte. A meglévő belső megoldások és nyílt forrású alternatívák áttekintése után az xterm.js és a Go backendbe épített SSH-híd lett a választott megoldás. Ez illeszkedett a Svelte-felülethez, és nem igényelt terminálügynököt a megfigyelt gépeken.

![Frissített gépsorok terminálikonnal](images/05.png)

*5. ábra. Ikonos gépvezérlők és külön terminálgomb. Az SSH-kész jelzés és az erőforrásmérés elérhetősége külön állapot.*

A sor terminálikonja külön oldalra vezet. A böngésző titkosított WebSocket-kapcsolatot nyit a monitorhoz, a Pi pedig közvetlen címmel SSH-zik a gépre; minden fül külön munkamenetet és pszeudoterminált kap. A Pi saját terminálja is a gazdarendszer SSH-kiszolgálóját éri el, ébresztő alias használata nélkül.

A monitorbelépés után a terminál külön SSH-felhasználónevet és jelszót kér. A mezők a terminál fölött maradtak, mert az SSH még a shell megnyitása előtt hitelesít. A jelszómező csatlakozáskor kiürül; a híd nem használ tárolt jelszót, SSH-agentet vagy monitorozási kulcsot. A számítógépek rögzített Ed25519-kiszolgálókulcsát a jelszó továbbítása előtt ellenőrzi.

![Anonimizált böngészős SSH terminál](images/06.png)

*6. ábra. A terminál, SSH-belépés előtt. Az „operator” helyettesítő név; a jelszómező üres, a kapcsolat bontott.*

A választott szabály szerint minden bejelentkezett monitorfelhasználó elérheti a terminál metaadatait és megkísérelheti az SSH-belépést, gépenkénti olvasási vagy vezérlési engedélytől függetlenül. A célgép külön hitelesít. Ez publikus passkey-belépés után is működik: a LAN/VPN-korlát a monitor saját jelszavas belépésére vonatkozik, nem a terminál SSH-jelszavára.

A híd engedélyezett célcímeket és pontos böngészős origin-ellenőrzést használ. A token és az SSH-jelszó az első WSS-üzenetben utazik, nem az URL-ben. A korlátozott számú munkamenet 15 perc beviteli tétlenség vagy nyolc óra után lezárul; a backend 30 másodpercenként újraellenőrzi a tokent. Bontáskor felszabadul az SSH-csatorna. A monitor nem rögzíti a termináltartalmat, a célgép naplózása ettől független.

A terminál és a gépvezérlő ikon azonos, 40 képpontos gombkeretet, hozzáférhető nevet és lebegő feliratot kapott. A fenntartott oszlopok megőrzik az igazítást, a terminál követi az ablakméretet, mobilon pedig kiegészítő vezérlőbillentyűk segítik a használatot.

### Ubuntu és Windows kiválasztása szabályos újraindítással

A számítási szerveren Ubuntu és Windows 11 is futtatható, ugyanazzal a hálózati címmel. A korábbi monitor azonban csak az Ubuntu SSH-profilját ismerte. A másik rendszer eltérő kiszolgálókulcsa és felhasználóneve miatt egy működő Windows is elérhetetlennek tűnhetett. Az első feladat ezért a két rendszer hitelesített felismerése és a célok ellenőrzése volt. Az újraindítás engedélyezése külön lépés maradt.

```text
Egy fizikai gépként kezeld a két rendszerrel telepített szervert.
Jelezd a ténylegesen futó operációs rendszert, és kínálj Ubuntu,
illetve Windows rendszerindítási célt. Először csak a felismerést
és az írás nélküli ellenőrzést telepítsd; újraindítást külön kérek.
```

Az egyszeri UEFI `BootNext` a következő indítás célját jelöli ki. A Wake-on-LAN nem választ OS-t, a felfüggesztés pedig a már futó rendszert folytatja: a váltáshoz valódi újraindítás és külön Linux/Windows-segéd kellett. Mindkét SSH-azonosság rögzített kulcsot kapott. Az írást és újraindítást a Pi és a gép beállításai külön engedélyezik; a Validate csak olvas, a megerősített Restart gépvezérlési jogosultságot igényel.

A szerző külön engedélyével szabályos Ubuntu → Windows → Ubuntu körpróba következett. Linuxon rendszereszköz, Windowson időzített SYSTEM-feladat indítja az újraindítást, kényszerített alkalmazásbezárás nélkül. A monitor tartós feladatban követi a folyamatot: a várt OS hitelesített SSH-válaszát, megváltozott indításazonosítót, elfogyasztott BootNext-et és megőrzött OS-betöltősorrendet vár. Hibás előkészítésnél nincs újraindítás; a hatperces időtúllépés nem vált ki ismétlést vagy tápelvételt. A monitor újraindítása sem játssza vissza a parancsot.

A körpróba sikerült, az Ubuntu mérései és az MLflow is visszatért. A firmware közben eltávolított régi CD/DVD- és hálózati bejegyzéseket: a nyers `BootOrder` megváltozott az OS-váltáskor, az Ubuntu/Windows betöltők relatív sorrendje viszont megmaradt. Az előkészítésen belül továbbra is pontos nyers egyezést ellenőriz a rendszer; egyik segéd sem írja át a normál sorrendet. Ez fontos különbség volt a kezdeti követelmény és a firmware tényleges viselkedése között.

A kártya kiemelése a választott célt, pipája a hitelesítetten futó OS-t mutatja. A szerző képernyőképes visszajelzése alapján pontosított működés szerint a Windows kijelölése még nem sikeres váltás. Az adott rendszerben nem támogatott Linux-mérések és felfüggesztési műveletek letiltva maradnak, az elavult adatok eltűnnek.

![Ubuntu és Windows rendszerindítás-választó](images/07.png)

*7. ábra. A választott cél Windows 11, a futó OS pipája Ubuntu mellett marad. A képhez nem indult újraindítás.*

### Tapo P115: fogyasztásmérés külön eszközként

A Tapo P115 már más típusú állapotot hozott a monitorba: hálózati készülékeket táplál, és az átjáró előtti alhálózaton kapcsolódik. A Pi felől végzett útvonal- és protokollpróba igazolta a helyi elérést. A tápelvétel ugyanakkor megszüntetné a monitor hálózatát, ezért az integráció csak mér, relét nem kapcsol.

A hálózati kapcsolat működött, a KLAP hitelesítési kihívás azonban hibával zárult. Ez önmagában nem bizonyította, hogy rossz a jelszó. A firmware-frissítés, kompatibilitási kapcsoló, újrapárosítás és alternatív protokoll próbái után is fennmaradt a hiba. A fiókjelszó megváltoztatása és a Pi privát hitelesítési fájljának frissítése után érkeztek meg az első valódi értékek: mintegy 274 W, 237 V és 1,376 A. A helyreállítás időpontja ismert, a korábbi hitelesítési eltérés belső oka nem bizonyított.

A Pi elkülönített Python-környezetében futó `python-kasa` csak olvasási kéréseket küld. A fiókadatok privát fájlban maradnak; a böngésző és a monitorkonténer csak a mérési pillanatképet kapja. Hitelesítési hibánál az automatikus próbálkozás a fájl újramentéséig szünetel. A P115 külön eszközsorba került: felül a teljesítmény és a napi energia, lenyitva a feszültség, áram, havi energia és két diagram látható.

A 30 másodperces gyűjtő percenként egy teljesítménymintát őriz 24 óráig, és legfeljebb 30 nap megfigyelt napi energiaértékét tárolja. A történet az aktiváláskor kezdődik: nincs visszatöltött múlt, a mai nap részleges, egy nap értéke az utolsó sikeres leolvasás. A két percnél hosszabb réseket a görbe nem köti össze. Hiba esetén a történet megmarad, a pillanatnyi adat elavul. Az olvasáshoz a gyűjtő Pi jogosultsága kell; a relé kikapcsolt állapota nem jelent hálózati elérhetetlenséget.

![Tapo P115 mérések és fogyasztástörténet](images/08.png)

*8. ábra. P115-mérések. A 24 órás és 30 napos címke időablakot jelöl; a görbe és az oszlop csak az addig összegyűlt adatot mutatja.*

### Eszközcsoportok és routerintegráció

A bővülő eszközkör végül az oldal szerkezetét is megváltoztatta. A három számítógép a Computers, négy router a Networking, a P115 a Home appliances szakaszba került. A közös sorforma megmaradt, a műveletek viszont eszköztípushoz kötődnek. A fejléc összesítője csak a számítógépeket számolja.

```text
Bontsd az eszközoldalt Számítógépek, Hálózati eszközök és Otthoni
készülékek szakaszokra. A routerek lenyitható soraiban legyen
diagnosztika, a támogatott Wi-Fi- és fényjelző-kapcsolók,
valamint külön SSH-belépést kérő terminál. A nem támogatott
vezérlőket ne jelenítsd meg működő lehetőségként.
```

![Eszközoldal három szakaszban](images/09.png)

*9. ábra. A három eszközszakasz. A hiányzó mérés és az ismeretlen OS önálló jelzés; a fejléc a számítógépeket összesíti.*

A routereket előbb írás nélküli képességfelméréssel vizsgálták. Az SSH-elérés nem jelentett egységes vezérlést: a firmware-ek más parancsokat és eltérő bizonyosságú visszajelzést adtak.

| Eszköztípus | Megvalósított vezérlés | A visszajelzés határa |
|---|---|---|
| ASUS RT-AX3000N / RT-AX57 | Külön 2,4 és 5 GHz-es rádió; szoftveresen kezelt LED-ek | A rádióállapot élő lekérdezésből származik; a LED-vezérlés nem jelent minden fizikai fényre kiterjedő elsötétítést. |
| ASUS RT-N12+ / RT-N11P B1 | 2,4 GHz-es rádió; csak a tápjelző LED | A rádió visszajelzése firmware-beállítás, a LED-é a kiadott parancs után követett állapot, nem fizikai érzékelés. |
| OpenWrt, TL-WR841N v9 | 2,4 GHz-es rádió; a firmware által elérhető LED-ek | A visszakapcsolás helyreállítja a beállított LED-triggereket; a hardveresen kötött fényekre nem terjed ki. |
| MikroTik RB2011UiAS | Külön LCD-kapcsoló | Nincs vezeték nélküli interfész, támogatott teljes LED-elsötétítés sincs; ezeket nem kínálja a felület. |

A vezetékes Pi korlátozott vezérlője rögzített eszközöket, műveleteket, állapotokat és rádiósávokat fogad. Ezeket a Go backend és a Python-segéd is ellenőrzi; tetszőleges shellparancs nem adható meg. A vezérlőkulcs a Pi-n marad. A routerek saját diagnosztikát és támogatott kapcsolókat kaptak, számítógépes ébresztés/felfüggesztés/újraindítás nélkül.

A diagnosztika a Pi olvasási, a kapcsolás ezen felül annak gépvezérlési jogosultságához kötött. A routerterminál a korábbi külön SSH-belépést használja. A régi eszközökhöz szükséges portok és kompatibilitási algoritmusok csak az adott routercélokra engedélyezettek; a számítógépek Ed25519-szabálya változatlan.

![Anonimizált routerdiagnosztika](images/10.png)

*10. ábra. Routerdiagnosztika: külön rádiókapcsolók, szoftveres LED-állapot, firmware, üzemidő, terhelés és memória. A kép készítésekor kizárólag a sor részleteinek megnyitása történt.*

A látható oldal 30 másodpercenként kér állapotot. Kapcsoláskor előbb függő jelzést, majd a megfigyelt választ mutatja; olvasási hibánál elavult adatot jelez és letiltja a kapcsolókat. Egy versenyhelyzetet is javítani kellett: a kapcsolás előtt indult, lassú lekérdezés nem írhatja felül az új állapotot. Ezt késleltetett böngészős válasszal ellenőrizték, hardverművelet nélkül.

### Mit igazoltak az ellenőrzések

| Terület | Rögzített ellenőrzés és eredmény |
|---|---|
| Állapot és GPU | Böngészőfrissítés nélküli ébresztési/felfüggesztési ciklus; négy gyűjtőteszt; élő SSH/API-adatok, teljes NVIDIA- és részleges Nouveau-mérések |
| Passkey és terminál | Virtuális hitelesítő, közvetlen API-tiltások; teszt-SSH shell, adatforgalom és átméretezés; éles kulcs- és hitelesítésiegyeztetés |
| Két operációs rendszer | Öt mesterséges EFI-teszt; sikeres, szabályos Ubuntu → Windows → Ubuntu körpróba, visszatérő mérések és szolgáltatás; újraindítás után megmaradó monitorfeladat |
| P115 | 15 célzott Python-teszt; valódi mérések, újraindítás után megmaradó minták, jogosultsági elutasítások |
| Routerek | Öt vezérlőteszt; vezetékes rádió- és fényjelző-próbák, visszaállított állapotok; jogosultságok és hibás műveletek elutasítása |
| Felület és build | Backend-/hálózati tesztek, production build, asztali és mobilpróbák; a teljes típusellenőrzés külön korlátja alább |

A táblázat a fejlesztés során rögzített eredményeket foglalja össze. A routerpróbák rádiókikapcsolás előtt időzített visszaállítást használtak. A terminál tesztkiszolgálón végzett sikeres shellpróbája nem igazolja a tényleges célgépi hitelesítő adatokkal történő belépést: az éles számítógépeknél és routereknél a rögzített kulcsot és a jelszavas hitelesítés lehetőségét ellenőrizték, az interaktív belépés külön felhasználói próba maradt. Az UEFI-körpróba pedig a konkrét gépre érvényes eredmény, nem általános firmware-kompatibilitási ígéret.

A production build sikerült, a teljes frontend-típusellenőrzésben azonban megmaradt a korábban dokumentált, generált Paraglide-fájl `async_hooks` hibája. A build és a típusellenőrzés eredménye külön szerepel. A publikáció szerkesztése nem változtatta meg az alkalmazást és nem indított új hardverpróbát.

A később ellenőrzött forrásállapot az UpSnap `59f60ce` és az infrastruktúra `fe7daa1` változata. A hozzájuk tartozó felületleírás szerint az eszközsorok már a közös leltárból megjelennek, a részletes számítógépes, router- és fogyasztási mérések betöltése előtt. A routerek külön frissülnek, így egy lassú célgép nem rejti el a többi eszközt. A még nem mintavételezett vezérlők tiltva maradnak. A dokumentáció hét sikeres numerikus és időablak-tesztet, sikeres production buildet és külön asztali, illetve mobil böngészős diagramellenőrzést is rögzít. Ezek a forrásdokumentációban megőrzött eredmények; a cikk frissítésekor új alkalmazásteszt vagy gépvezérlés nem történt.

A fejlesztés ellenőrizhető feltételeket rendelt az ébresztés befejezéséhez, a futó operációs rendszer azonosításához, a grafikonok adatlefedettségéhez és a kapcsolók állapotjelzéséhez. A szerző határozta meg ezeket a követelményeket és dokumentálta a használat során tapasztalt eltéréseket. A Codex a megvalósítást, a telepítést és az ellenőrzést végezte. Az eredmény az adott infrastruktúrához illesztett UpSnap-alapú felügyeleti rendszer.

### Újrahasználható példa a hiányzó GPU adatok kezelésére

A mellékelt `gpu_summary.py` a monitor GPU-mezőinek egy részhalmazából készít megjeleníthető szöveget. A `gpu-sample.json` két GPU mesterséges mintaadatait tartalmazza: az elsőnél a terhelés értéke `0`, a másodikhoz csak hőmérséklet tartozik. A minta nem szervermérésből származik.

A megjelenítés alapfeltétele:

```python
def display(value, unit, maximum=None):
    value = counter(value, maximum)
    return '—' if value is None else f'{value:g}{unit}'
```

A teljes segéd `counter` függvénye az érvénytelen értékeket, köztük a negatív és nem véges számokat is kiszűri. A hiányzó vagy `null` érték `—` marad; a valódi `0` érték viszont `0%` vagy `0 W` formában jelenik meg. A VRAM-adat bájtban érkezik, és csak konzisztens használt/összes értékből készül kijelzés.

Python 3.8 vagy újabb elegendő, külön csomag nem szükséges. A melléklet `examples` könyvtárában:

```sh
python3 -B gpu_summary.py < gpu-sample.json
python3 -B -m unittest -v test_gpu_summary.py
```

| Mintabemenet | Terhelés | VRAM | Hőmérséklet | Teljesítményfelvétel |
|---|---|---|---|---|
| GPU A | 0% | 1.0 / 8.0 GiB | 50 °C | 25 W |
| GPU B | — | — | 33 °C | — |

A mellékelt négy teszt a nulla értéket, a részleges hőmérsékletadatot, a `null` mezőt és az érvénytelen számlálókat ellenőrzi; mind sikeresen lefutott. A példa saját, azonos szerkezetű gyűjtőkimenettel is használható. Nem csatlakozik hálózathoz és nem ír fájlt; a gyűjtés frissességét és a hozzáférést a befogadó rendszernek kell ellenőriznie.

[GPU adatkezelési példa forráskóddal és tesztekkel](examples/README.md) · [A GPU példa használati útmutatója](examples/README.md)

## Források és anonimizált hivatkozások

- [UpSnap nyílt forrású projekt](https://github.com/seriousm4x/UpSnap) — az alapalkalmazás, technológiái és az upstream hozzáférési figyelmeztetése.

- [NVIDIA System Management Interface](https://docs.nvidia.com/deploy/nvidia-smi/index.html) — a GPU-lekérdezés hivatalos dokumentációja.

- A fejlesztési beszélgetések; a fork `docs/dashboard-ui.md`, `docs/power-controls.md`, `docs/authentication.md`, `docs/dual-boot.md` leírásai; a telepítés `docs/monitor.md`, `monitor/boot/README.md` és `monitor/routers/README.md` dokumentumai.

- Monitor felülete — anonimizált helyettesítő: `https://monitor.example.invalid/monitor/`.

- Saját fork — anonimizált helyettesítő: `https://git.example.invalid/team/service-monitor`.

- Telepítési konfiguráció — anonimizált helyettesítő: `https://git.example.invalid/team/home-services`.
