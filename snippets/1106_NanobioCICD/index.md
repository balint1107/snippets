---
layout: default
codename: NanobioCICD
title: "Labor alkalmazások tesztelése és kiadása GitHub Actions és Codex segítségével"
tags: snippets mieset
authors: Béres Bálint
---

<style>
/* Hosszú inline azonosítók és fájlnevek tördelése a tanszéki sablonban. */
.main-content :not(pre) > code { overflow-wrap: anywhere; }
</style>

# Labor alkalmazások tesztelése és kiadása GitHub Actions és Codex segítségével

A fejlesztés célja a laboratóriumi képfeldolgozó és bioszenzoros kiértékelő alkalmazások ellenőrizhető kiadási folyamatának kialakítása volt. A követelmények közé tartozott a más számítógépeken történő telepítés és a hibajavítások azonosítható verzióként való terjesztése. A Python, a Qt grafikus felület és a gépi tanulási könyvtárak kompatibilitását a telepített környezetben is ellenőrizni kellett.

Az OpenAI Codex a GitHub Actions munkafolyamatok kialakítását, a tesztek bővítését, a függőségek rögzítését, a Windows-telepítők készítését és a kiadási hibák diagnosztizálását végezte. A szerző határozta meg a működési követelményeket, a tesztadatokat és a kiadási szabályokat. A Codex elkészítette a módosításokat, futtatta az ellenőrzéseket, és külön utasításra végrehajtotta a verziózási és publikálási lépéseket. A munka eredménye több alkalmazást összekapcsoló kiadási rendszer lett: a GitHubon tesztelt forráskódhoz rögzített futtatókörnyezet tartozik, a központi alkalmazáskezelő pedig csak sikeres ellenőrzés után aktiválja az új verziót.

## Tanulságok

- **A workflow elkészítése még nem bizonyítja, hogy a CI működik.** Ellenőrizni kell, hogy a GitHub valóban elindította-e, melyik commitot tesztelte, és hogyan fejeződött be.

- **A telepített alkalmazást is tesztelni kell.** A forráskód tesztjei mellett a környezet létrehozása, a program indítása és a telepítő működése külön ellenőrzést igényel.

- **A függőségek az alkalmazás kiadásának részei.** Egy általános csomaglista különböző gépeken eltérő Qt-, Torch- vagy CUDA-változatot eredményezhet. A platformonként rögzített csomagok ezt kiszámíthatóbbá teszik.

- **Az MI által javasolt javítás hatását ellenőrizni kell.** A Windows-indítási hibánál a kezdeti kerülőmegoldást környezeti javítás váltotta fel; a GPU-képességet pedig külön vizsgálni kellett a CPU-s importteszt mellett.

- **A tesztelés költsége optimalizálható.** A Cardio integrációs tesztjeinek mért futásideje 261,73 másodpercről 77,29 másodpercre csökkent egy redundáns exportellenőrzés szűkítésével. Ez körülbelül 70,5%-os időcsökkenés az adott helyi mérésben, nem a teljes CI-re vonatkozó gyorsulás.

## Az eredmény használata

A labor jogosult felhasználója a kezelő címkézett GitHub-kiadásából töltheti le a Windows x64 telepítőt. Telepítés után a kezelőben kiválasztja az alkalmazást és a stabil csatornát. A kezelő letölti a címkéhez tartozó forrást, létrehozza a rögzített környezetet, majd ellenőrzi az importot. A telepített plugin elindítása és egy ismert kis minta megnyitása a következő felhasználói próba. A projekt GitHub-hivatkozásai jogosultságot igényelnek; a kiadás azonosítóit és az ellenőrzött eredményeket alább közlöm.

## A munkafolyamat tanulságos részletei

### Kiinduló helyzet és eszközök

A Nanobio alkalmazások külön GitHub-repozitóriumokban fejlődnek. A Cardio Evaluator bioszenzoros és mikroszkópos méréseket értékel ki; a Microscope Segmentation objektumokat szegmentál; a Cellpose Trainer képekből és maszkokból tanít modelleket. A közös hibajelentési könyvtár és az alkalmazáskezelő további repozitóriumokban található. A mikroszkópos szegmentáló korábbi neve `cell-thresholder` volt, ezért a korai kiadások történetében ez a név szerepel.

A CI, vagyis a folyamatos integráció itt a kód és a telepítés automatizált ellenőrzését jelenti. A kiadási automatizálás a tesztelt verzióból telepítőt készít, majd feltölti azt a GitHub Releases felületére. A laboratóriumi gépeken a frissítés felhasználói művelet marad: a rendszer ellenőrzött csomagot és telepítési folyamatot biztosít.

A fő eszközök a GitHub Actions, a pytest és unittest tesztkeretrendszerek, a micromamba környezetkezelő, a conda-lock függőségrögzítő, valamint a Windows-csomagoláshoz a PyInstaller és az Inno Setup voltak. A Codex a server-local gép forráskódját és terminálját használta; több korábbi ellenőrzés külön Windows-gépen, SSH-n keresztül futott.

### A CI kialakítása a Cardio Evaluatorban

A szerző a fő ágon és a verziócímkézett kiadásoknál automatikus tesztelést kért. A Codex három operációs rendszerre készített GitHub Actions konfigurációt, rendezte a közös `nanobio_core` almodul HTTPS-alapú letöltését, és a tesztkörnyezet telepítését is beépítette.

A kezdeti próbálkozás fontos hibát mutatott meg: a feltöltött workflowhoz nem keletkezett futás. Először a jogosultságok és a GitHub beállításai is felmerültek lehetséges okként. A további vizsgálat azonban egy érvénytelen, mátrixból megadott shell-beállítást azonosított. Ennek javítása után a főági, a címkézett és a kézzel indított futások is elindultak. Ekkor már valódi alkalmazáshiba jelent meg: a NumPy 2 által eltávolított `np.Inf` használata a közös könyvtárban. A CI így a workflow hibája után egy addig rejtett kompatibilitási problémát is láthatóvá tett.

A szerző ezt követően előírta, hogy a tesztek valódi példamérésen ellenőrizzék az adatbetöltést, az előfeldolgozást, a sejtek lokalizációját, a mikroszkópos illesztést, a szegmentációs stratégiákat és az exportokat. A teljes képadat-import tizenkét mérési kutat ellenőrzött; a részletes feldolgozáshoz rögzített véletlenmaggal kiválasztott négy kutat használtak, hogy a futás megismételhető legyen.

Az alábbi kérés a beszélgetések szakmai tartalmának nyelvileg szerkesztett összefoglalása, nem szó szerinti idézet:

```text
Bővítsd a teszteket a példamérés alapján az adatbetöltés,
előfeldolgozás, lokalizáció, illesztés és export ellenőrzésére.
A CI külön környezetben a telepítést is próbálja ki.
```

A kialakított felosztásban Windows, Linux és macOS alatt telepítési és rövid működési tesztek futnak. A részletes, mérési adatokra épülő integrációs tesztek Linuxon futnak. A grafikus részeket képernyő nélküli Qt-beállításokkal ellenőrizzük. A kibővített teszteléshez tartozó GitHub Actions futás sikeresen befejeződött.

Később kérésemre a Cardio és a mikroszkópos alkalmazás automatikus CI-indítása a `v*` címkékre szűkült, a kézi indítás megmaradt. Ez tudatos kiadási szabály volt; egy címke nélküli főági módosítás ezekben a repozitóriumokban ezért nem indít automatikusan tesztet.

### A Windows-hiba javítása és kiadása

A mikroszkópos alkalmazás Windows alatt a Cellpose betöltésekor is összeomolhatott. A probléma a tudományos csomagok és az OpenMP-futtatókörnyezet együttműködését érintette. A Codex először egy importálási kerülőmegoldást készített, amelyet regressziós tesztekkel, Windows-indítással és CI-futtatással ellenőrzött.

Egy következő körben a javítás a függőségek szintjére került: a Torch telepítése a conda által kezelt csomagokhoz igazodott, és a korábbi kerülőmegoldás eltűnt. A `v0.0.4` kiadás előtt új környezetben ellenőrizték a Cellpose betöltését, egy kis képen a szegmentációt, majd a program indítását a tényleges telepítési könyvtárból. A kiadás GitHub Releases bejegyzése is elkészült.

A szerző visszajelzései és a futási eredmények alapján a kezdeti kerülőmegoldást a telepített csomagok összhangját biztosító javítás váltotta fel. A későbbi lockfile-vizsgálat azt is megmutatta, hogy az általános Torch-függőségből előállított Windows-környezet CPU-változatot rögzíthet. A GPU-támogatáshoz ezért külön csomagválasztás és a lockfile-ok újragenerálása kellett. Egy sikeres importteszt önmagában nem igazolja a GPU használhatóságát.

### Reprodukálható pluginverziók és frissítések

A telepítés következő lépése a platformonkénti explicit lockfile-ok bevezetése volt. Ezek konkrét csomagverziókat, csomagforrásokat és ellenőrzőösszegeket rögzítenek. A Cardio és a mikroszkópos alkalmazás négy platformra kapott ilyen fájlokat: Windows x64, Linux x64, valamint Intel és Apple Silicon macOS. A lockfile-okat tartalmazó `v0.1.0` kiadások külön azonosítható verzióként jelentek meg, például a Cardio Evaluatorban.

Az alkalmazáskezelő, az env-manager a plugin leírófájljából olvassa ki a repozitóriumot, a verzióválasztás szabályát, a platformhoz tartozó lockfile-t, az indítóparancsot és a működési ellenőrzést. A stabil csatorna szemantikus verziócímkét választ, a béta csatorna az adott ág legújabb commitját. A letöltött forrás és a hozzá tartozó környezet verziózott, elkülönített helyre kerül.

1. A kezelő kiválasztja a verziót, majd letölti a forrást az almodulokkal együtt.
2. A platformhoz rögzített függőségekből elkészíti az elkülönített környezetet, és ellenőrzi az alkalmazás importját.
3. Siker esetén az új verziót aktiválja. Hiba esetén a korábbi működő verzió marad aktív.

A Codex az aktív környezetre mutató állapot mentését is megerősítette. Ha a telepítés vagy az importellenőrzés hibázik, a korábbi működő verzió megmarad. Az örökölt Python- és Conda-beállításokat kiszűri a kezelő, és külön ellenőrzi, hogy a program valóban a saját környezetét használja-e.

A hibajelentési könyvtár egy további tanulságot adott: a conda-lock explicit fájljainak megjegyzéssoraiban szereplő pip-csomagokat a puszta micromamba-telepítés nem telepítette. Így a környezet létrehozása sikeres lehetett, miközben a `sentry-sdk` hiányzott. A jelenlegi kezelő ezeket a rögzített pip-bejegyzéseket külön telepíti az ellenőrzés előtt. A függőségrögzítés helyességéhez a telepítőnek a teljes fájlformátumot értelmeznie kell.

### A központi Windows-telepítő kiadása

Az env-manager saját Windows-telepítőt kapott, hogy a felhasználónak ne kelljen előre Python-környezetet telepítenie. A kiadási workflow egy `v*` címke feltöltésekor indul: lefuttatja a teszteket, PyInstallerrel összecsomagolja az alkalmazást, Inno Setuppal telepítőt készít, ellenőrzi a telepítőt, majd feltölti a GitHub Releases felületére.

A `v0.1.10` kiadásnál a beszélgetés 46 sikeres helyi tesztet, valamint sikeres GitHub CI- és Windows-kiadási futást rögzített. A Windows-kiadási futás sikeres eredménye utólag is ellenőrizhető, a release-listában pedig szerepel a verzióhoz tartozó telepítő. A csomagolás így nem állt meg egy létrejött `.exe` fájlnál: a telepítő ellenőrzése és az artifact publikálása is a folyamat része lett.

A helyi Windows-build továbbra is hasznos maradt. A Codex SSH-n keresztül tudta elkészíteni és vizsgálni a csomagot, amikor a még nem publikált változatot kellett tesztelni. Ezek a próbák külön bizonyítékként szerepelnek a GitHub által commitból vagy címkéből készített kiadások mellett.

#### Egy kiadás a címkétől a letölthető fájlig

Az ellenőrzött **v0.2.0** címkéhez ugyanaz a forrásverzió tartozott a CI-ben és a Windows-csomagoláskor: `703a539606222f9bd95c6b6c19c94009721e6213`.

| Ellenőrzés | Rögzített eredmény |
|---|---|
| A címke CI-futása | A 27012918429-es futás sikeresen lezárult. |
| A Windows-telepítő elkészítése | A 27012918426-os futásban a build, a telepítő rövid működési próbája és a fájl közzététele egyaránt sikerült. |
| A letölthető fájl | `nanobio-eval-manager-v0.2.0-windows-x64-setup.exe`, 36 028 273 bájt. SHA-256: `750f18f08da9ed9996eada60f99fc5c2b7a31a9636ad92ee5406382862a0235b`. |

Ezzel a címke, a tesztelt forrás és a telepítő összekapcsolható. A később elérhetővé vált Windows-ellenőrzési jegyzőkönyv már sikeres natív buildet, telepítést és plugin-életcikluspróbákat rögzít. A Microscope, Trainer és Cardio alkalmazás kiadási és béta csatornáján is sikerült a telepítés, frissítés, hibás frissítésből való helyreállítás és eltávolítás. A kezelő frissítése és a védett törlés újrapróbálása is sikerült; az éles telepítés állapotának, tulajdonosi nyilvántartásának és futtatható fájljainak lenyomatai megmaradtak.

A jegyzőkönyv feldolgozásakor 93 alkalmazás-, manifest-, teszt- és csomagolási fájl bájtra egyezett az ellenőrzött állapottal. Az ezt követő módosításokat a Windows-próba már nem fedi le. Az ellenőrzött munkapéldány HEAD-je `43427fa`, és nem commitolt módosításokat is tartalmaz. A hozzá kapcsolódó fejlesztési összefoglaló a vizsgált módosítások izolált másolatában, Linuxon 287 sikeres tesztet és 7 altesztet rögzít. A commitazonosító önmagában ezért nem azonosítja a teljes vizsgált munkafát. A korábbi Windows-próba és ez a helyi tesztkör eltérő állapot bizonyítéka; egyik sem helyettesíti az aktuális csomag teljes Windows-ellenőrzését.

A GitHubon a legutóbb ellenőrzött CI-futás (`34247077985`, `78b3254` forrásverzió) sikertelen volt. Ez más forrásverzió, mint a helyi `43427fa`; a helyi teszteredményből ezért nem következik sikeres GitHub CI. A fejlesztési dokumentáció további kiadási kockázatként jelöli a sikertelen állapotmentést megelőző eltávolítás és az ideiglenes útvonaltól függő lockfile-azonosítás kezelését. Az interaktív grafikus használat, a GPU-s következtetés vagy tanítás és a friss macOS-telepítés külön ellenőrzést igényel. A [verziókhoz és futásokhoz kötött összesítő](data/ellenorzott-eredmenyek.json) ezeket az eredményeket külön őrzi.

### Az alkalmazások eltérő készültségi szintje

A közös kiadási mintát nem minden alkalmazás vezette be egyszerre. Az első leltárban a helyi munkapéldányok a következő állapotot mutatták.

| Alkalmazás | Automatizált ellenőrzés és kiadás |
|---|---|
| Nanobio Eval Manager | Linux és Windows CI; címkére induló Windows-csomagolás, telepítőteszt és release-asset feltöltés. |
| Nanobio Cardio Evaluator | Három operációs rendszeren telepítési és rövid tesztek; Linuxon részletes integrációs tesztek; címkés és kézi CI. |
| Nanobio Microscope Segmentation | Címkés és kézi Linux CI, telepítés, import és kijelölt regressziós tesztek; platformonként rögzített plugin-környezetek. |
| Nanobio Cellpose Trainer | Négyplatformos lockfile-ok, pluginleíró és verziózott kiadások; a vizsgált checkoutban nincs saját Actions workflow. |
| Nanobio Reporting | Push és pull request eseményre induló Linux-tesztek; közös könyvtárként integrálódik az alkalmazásokba. |
| Nanobio Microscope Mask Annotation | Címkés és kézi Linux CI; telepítés, grafikus ablak létrehozása képernyő nélkül és tesztfuttatás. |
| Nanobio Image Aligner | Telepítőszkriptek és platform-lockfile-ok; az env-manager integrációját a dokumentáció későbbi lépésként kezeli, saját Actions workflow nincs. |
| Nanobio Holomonitor Analyser | Helyi futtatás és validáció; a vizsgált checkoutban nincs GitHub Actions workflow. |

A Trainer integrációjánál a sorrend is számított: előbb az alkalmazásnak kellett megkapnia a lockfile-okat és az első címkét, hogy a kezelő stabil csatornája létező kiadásra mutasson. A későbbi v0.1.1 kiadás már a közös hibajelentési integrációt is tartalmazta.

#### Az alkalmazások ellenőrzési útvonalai

A frissített leltárban az Actions-munkafolyamat megléte, annak GitHub-futása, a kezelő pluginpróbája és a helyi ellenőrzés külön bizonyíték. Az alábbi táblázat a lekért futások és munkapéldányok állapotát rögzíti; az első leltár történeti adatai ettől elkülönülnek.

| Alkalmazás | Saját Actions a vizsgált tárban | A terjesztés ellenőrzési útja |
|---|---|---|
| Eval Manager | CI és Windows-kiadás | A v0.2.0 telepítő kiadása igazolt. A legutóbb vizsgált CI sikertelen; a külön Windows-életciklusjegyzőkönyv korábbi állapotot igazol. |
| Cardio Evaluator | CI | A `46309531670` CI-futás sikeres, forrásverzió: `85da020`. Platformonkénti telepítési próbák és pluginellenőrzés. |
| Microscope Segmentation | CI és Dependency Graph | A `46309308946` CI-futás sikeres, forrásverzió: `ab56ff4`. A külön Dependency Graph-futás függőségleltár, nem alkalmazásteszt. |
| Cellpose Trainer | 0 | Címkézett plugin és a kezelőben végzett telepítési, importálási próba |
| Reporting | CI | A `24893113818` CI-futás sikeres, forrásverzió: `4590d79`. A fogyasztó alkalmazások integrációja külön ellenőrzési kör. |
| Microscope Mask Annotation | CI | A workflow elérhető; a lekért futáslistában nem szerepelt futás. A leírt Linux-próbákból nem következik igazolt GitHub CI-siker. |
| Image Aligner | Helyi CI-leírás; távoli forrás nincs beállítva | A `d4b9078` munkapéldány Linux-, Windows- és macOS-tesztekhez tartalmaz workflow-t. Távoli futása nem igazolt. |
| Holomonitor Analyser | 0 | Helyi futtatás és validáció |

### Az MI munkájának ellenőrzése

A szerző a működési és elfogadási feltételeket határozta meg. Előírta a valódi mérési adatok használatát, a telepítés tesztelését, a címkézett kiadási szabályt és a Windows-példányok ellenőrzését. A Codex ezekhez megkereste a kapcsolódó repozitóriumokat, elkészítette a kódot és a workflowkat, majd bemutatta a hibákat és a futási eredményeket.

Egy másik, nyelvileg szerkesztett kérés jól összefoglalja ezt az ellenőrzési szemléletet:

```text
Készítsd el a Windows-telepítőt, és a csomagolt alkalmazással
ellenőrizd a pluginok telepítését, indítását és eltávolítását.
A kiadásnál a GitHub Actions eredményét és a feltöltött artifactot is igazold.
```

A megmaradó korlátokat is figyelembe kellett venni. Az importellenőrzés nem bizonyít teljes grafikus működést, modelltanítást vagy GPU-kompatibilitást. A kompatibilitási vizsgálatban például a kezelő túl új Qt- és DINOv3-importokat várt el régebbi, egyébként megfelelő pluginverzióktól. A javított ellenőrzések ezért az adott alkalmazás saját moduljait töltik be, és a kiválasztott kiadás függőségeit hagyják érvényesülni. A javítást Windows alatt telepítéssel, frissítéssel, hibás frissítésből való helyreállással és eltávolítással ellenőrizték.

A létrejött folyamat a több repozitóriumból és gépből álló kiadási rendszer ellenőrzését támogatja. Az elfogadási feltételek kiterjednek a CI-futás meglétére, a tesztelt commit azonosítására, a környezet létrehozására, a telepített program indítására és a kiadási csomag elérhetőségére.

## Források

- A Cardio CI, a Windows-telepítő és a kiadási feltételek kialakítását a fejlesztési beszélgetések és a címkéhez tartozó futási naplók dokumentálják.

- A pluginok telepítési és helyreállítási próbáinak környezetét a kezelő Windows-ellenőrzési jegyzőkönyve rögzíti.

- Az alkalmazások README-jei és `.github/workflows/` fájljai; az env-manager `docs/plugin-runtime-lockfiles.md`, `docs/windows-plugin-install-review.md` és `docs/package-manager-simplification-review.md` dokumentumai, az eltérő forrásállapotok elkülönítésével.

- Élő GitHub-ellenőrzés: a hivatkozott Cardio CI-futások, a Windows-kiadási futás és a kiválasztott release-bejegyzések.
