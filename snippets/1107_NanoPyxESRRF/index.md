---
layout: default
codename: NanoPyxESRRF
title: "NanoPyx eSRRF optimalizálása és verzióinak összehasonlítása Codex segítségével"
tags: snippets mieset
authors: Béres Bálint
---

<style>
/* Hosszú inline azonosítók és fájlnevek tördelése a tanszéki sablonban. */
.main-content :not(pre) > code { overflow-wrap: anywhere; }
</style>

# NanoPyx eSRRF optimalizálása és verzióinak összehasonlítása Codex segítségével

A feladat az extracelluláris vezikulák mikroszkópos vizsgálatában használt eSRRF képrekonstrukció optimalizálása volt. Az extracelluláris vezikulák sejtek által kibocsátott, apró membránhólyagok. A rekonstrukció több felvételből állít elő részletgazdagabb képet; ebből a szegmentáció különálló objektumokat és határaikat jelöli ki. Az objektumkijelölés alapján történik a vezikulák számlálása és átmérőjük mérése. Ezért a gyorsítás csak akkor használható, ha a mérési eredményeket is megőrzi.

Az OpenAI Codex asztali alkalmazása végezte a forráskód elemzését, a mérőszkriptek és a GPU-s kód elkészítését, a tesztek futtatását és az eredmények rendszerezését. A szerző jelölte ki az összehasonlítandó változatokat, kérte a történeti objektumhatárok visszaállítását, és előírta a szegmentáció és a képminőség ellenőrzését is. A végső, PEV jelölésű vezikulamintákon a NanoJ működését közelítő változat átlagos rekonstrukciós és exportideje **47,15 másodpercről 4,19 másodpercre** csökkent vizsgált képrégiónként (ROI), ami **11,2-szeres gyorsulás**. A detektálási mutatók megmaradtak, de az eredmények nem váltak minden képponton azonossá. Ez a gyorsulás a korábbi, lassú Python-közelítéshez viszonyított eredmény; az eredeti Java NanoJ-plugin sebességét külön kísérlet mérte.

## Tanulságok

- **Profilozást érdemes kérni a gyorsítás előtt.** A vizsgált kétképkockás részfeladat idejének körülbelül 83%-át CPU-n futó Fourier-interpoláció töltötte ki, miközben más számítások már GPU-n futottak.

- **Az összehasonlítás feltételeit előre kell rögzíteni.** Ugyanazokat a képkockákat, rekonstrukciós paramétereket és szegmentációs szabályokat használtak. Külön vizsgálták a történeti referencia reprodukálását és a meglévő módszer gyorsítását.

- **A könyvtárfrissítés algoritmusváltozást is jelenthet.** A NanoPyx 2.0.3 Fourier-interpolációja gyorsabb volt, de eltért a korábbi változat kimenetétől.

- **A GPU-s megvalósításon túl a szervezési költséget is csökkenteni kellett.** Az OpenCL környezetek és lefordított programok újrafelhasználása, valamint a nagyobb képkockacsomagok további gyorsulást hoztak.

- **Azonos pontossági mutató még nem jelent azonos képet.** A felismert objektumok számát, a határok egyezését és az átmérőeltérést külön ellenőrizték. Egyetlen összesített százalék nem helyettesítette ezeket.

- **A sikertelen és negatív eredmények is hasznosak voltak.** A korábbi kiadás nagyobb csomagjai hibáztak; a vizuálisan kedvezőbb vagy hasonlóbb intenzitáskép pedig nem feltétlenül adott jobb szegmentációt. Az eredeti NanoJ futtatása és a képkockatartomány ellenőrzése később azt is megmutatta, hogy az algoritmus neve mellett az adatfeldolgozás beállításai is meghatározóak.

## Az eredmény használata

A fejlesztés eredménye külön kísérleti megvalósítás és összehasonlító szkriptek sora. A kísérlet megőrizte a termelési NanoPyx 1.0.0 környezetet. Az optimalizálás a NanoJ működését közelítő Fourier-alapú változatot gyorsítja; a régi, más interpolációt használó megvalósítás a vizsgált bemeneten továbbra is gyorsabb volt.

A kísérletek Python 3.11 alatt, NVIDIA GeForce RTX 3090 GPU-val futottak. A NumPy a tömbműveleteket, a CuPy ezek GPU-s végrehajtását, az OpenCL pedig a további GPU-s számításokat szolgálta. Az eredményeket táblázatokban és ábrákon foglaltuk össze. Az eltérő NanoPyx-verziók elkülönített tesztkörnyezetben futottak.

A megőrzött `bd021309` forráspillanatképben mindkét alábbi szkript a `scripts/segmentation/` könyvtárban található. Tartalmuk bájtra egyezik az auditban megőrzött másolatokkal. A később integrált NanoPyx-változat azonosítója `d67a79fe`. Az alábbi parancsok a kísérleti munkakörnyezetre vonatkoznak; a futtatáshoz a mérési képek, a modell és a referenciakontúrok is szükségesek.

| Melyik eredményt szeretném ellenőrizni? | Olvasási útvonal |
|---|---|
| A 90 képkockás Python-közelítés gyorsítása | A tíz PEV-régió [két közölt átlagideje](data/pev-90-kozolt-atlagidok.csv) alapján 47,15 / 4,19 ≈ 11,25, összhangban a közölt 11,2-szeres gyorsulással. A melléklet az eredeti összefoglaló két kerekített értékét őrzi. |
| Pontosság a hosszabb, 490 képkockás ablakban | A [szegmentációs táblában](data/nanoj-nanopyx-490-frame-summary.csv) a `GPU FFT sensitivity6.5` sor, `Global-LOO area40` módszer és 0,5-ös IoU mellett az F1 91,43%. Az időt ugyanennek a kísérletnek a [futásidőtáblája](data/nanoj-nanopyx-490-frame-runtime.csv) adja. |
| Könyvtárverziók teljesítménye az öt lektinmintán | A [verziónkénti mérésekben](data/release-summary.csv) minden sor egy verzió, számítási mód és képkockacsomag kombinációja. |

A verzió-összehasonlító mérőszkript paraméterei a vizsgált kiadás, a számítási mód és a képkockacsomag mérete. Például:

```bash
python test_nanopyx_release_runtime.py \
  --version 2.0.3 --engine gpu-fht --batch-size 10 --reuse-opencl
```

A PEV mintákon a rekonstrukciós változatok futtatását közös kiértékelés követte.

```bash
python test_pev_reconstruction_wireframes.py --engine mimic
python test_pev_reconstruction_wireframes.py --engine gpu
python test_pev_reconstruction_wireframes.py --engine gpu-real
python test_pev_reconstruction_wireframes.py --engine gpu-sens5
python test_pev_reconstruction_wireframes.py --evaluate
```

A példákban csak a mérőszkriptek neve és a kísérletet meghatározó paraméterek szerepelnek. A megőrzött `bd021309` forrásállapot `scripts/segmentation/` könyvtárából értelmezhetők; a futtatás a mérési képeket, a szegmentációs modellt és a visszaállított referenciahatárokat is igényli. A cikk mellékletei az eredmények ellenőrzésére alkalmas táblázatok, nem önállóan futtatható teljes kutatási adatcsomag.

### A történeti mérés és a fenntartott feldolgozási folyamat

A később ellenőrzött projektforrás azonosítója `9fdacc17`. Ennek dokumentált belépési pontja a `scripts/run-full-stack-train-eval.py`, közös konfigurációja a `config/segmentation/config.yml`. Az alapbeállítás 100 képkockát, `[0,100)` tartományt, 5-ös érzékenységet, 2,5-ös sugarat, 5-ös nagyítást és koordinátaalapú rezgéskorrekciót használ. A feldolgozás SevenUp-korrekciót, méréscímkéhez rögzített küszöböket és hétképpontos szegélyvágást is tartalmaz.

Ez a fenntartott folyamat eltér a cikk 90 és 490 képkockás összehasonlításaitól. A közölt 11,2-szeres gyorsulás és F1-értékek továbbra is az eredeti kísérleti beállításokra érvényesek. A projekt újabb belépési pontjának megléte nem jelent új teljesítménymérést, és a történeti parancsok nem helyettesíthetők vele változatlan feltételeket feltételezve. Az új konfiguráció melletti sebesség és pontosság megállapításához külön mérés szükséges.

## A munkafolyamat tanulságos részletei

### A probléma pontosítása

Az **SRRF** (super-resolution radial fluctuations) fluoreszcens képsorozatból nyer ki a hagyományos felvételnél finomabb térbeli részleteket. A fényesség időbeli változásait és a környező képpontok fényességváltozásának irányát használja fel. Az **eSRRF** ennek továbbfejlesztett változata: a cél a részletek jobb megőrzése és a mesterséges képi mintázatok csökkentése. A módszereket [Gustafsson és munkatársai](https://doi.org/10.1038/ncomms12471), illetve [Laine és munkatársai](https://www.nature.com/articles/s41592-023-02057-w) ismertetik.

A **NanoJ-eSRRF** az ImageJ/Fiji környezetben használható megvalósítás; a **NanoPyx** Pythonban biztosít mikroszkópos képfeldolgozó eljárásokat és gyorsított végrehajtást. Ebben az esettanulmányban a „NanoJ-mimic” a NanoJ működését közelíteni próbáló kísérleti változat rövid neve, nem bizonyítottan azonos eredményt adó másolat. A NanoPyx hátterét a [keretrendszert bemutató publikáció](https://www.nature.com/articles/s41592-024-02562-6) írja le. A vizsgálat célja a változat gyorsítása volt az objektumszám- és átmérőmérések használhatóságának megőrzésével.

Az alábbi promptok a beszélgetésből származó kérések nyelvileg szerkesztett változatai, az eredeti szakmai tartalom megtartásával. A hozzájuk írt eredményösszefoglalók a végrehajtott méréseket foglalják össze; nem szó szerinti modellválaszok.

```text
Why is the NanoJ-mimicking implementation slower than the current version?
What optimizations could reduce its execution time?
```

A szerző először a lassulás okának és a gyorsítás lehetőségeinek vizsgálatát kérte a Codextől. A Codex átnézte a számítási útvonalat és mérési kódot készített, így kiderült, melyik művelet foglalja le az idő nagy részét. A következő lépést már ez a mérés határozta meg: a legköltségesebb interpolációt kellett gyorsítani.

### A szűk keresztmetszet megkeresése

A profilozás — az egyes számítási lépések futásidejének mérése — egy bemelegített, kétképkockás részfeladatban 0,974 másodperces összidőt mutatott. Ebből 0,810 másodpercet, körülbelül 83%-ot tett ki a Fourier-interpoláció. Ez egyetlen mintán végzett diagnosztikus mérés volt, nem a teljes adathalmaz átlagos költségmegoszlása.

Az **interpoláció** sűrűbb képpontrácsra számítja át a képet. A Fourier-változat ehhez térbeli frekvenciákra bontja a képet, majd nagyobb rácson állítja vissza; a transzformáció gyors számítására szolgál az **FFT** (fast Fourier transform). A nagyobb képpontszám önmagában nem jelent több mért részletet. Az FFT klasszikus algoritmusát [Cooley és Tukey](https://research.ibm.com/publications/an-algorithm-for-the-machine-calculation-of-complex-fourier-series) írta le.

A vizsgált kép ötszörös nagyítás mellett 1280 × 1280 képpontos lett. A fényesség vízszintes és függőleges változását leíró két gradiens interpolációja 2560 × 2560 méretben futott. Ezek Fourier-transzformációja még a központi processzoron (CPU) történt. A Codex CuPy segítségével a grafikus processzorra (GPU) helyezte át ezt a számítást, megtartva a korábbi szélkezelést, intenzitásskálázást és számábrázolási pontosságot. Így a gyorsabb végrehajtás hatását külön lehetett ellenőrizni.

Az első, öt lektinmintán futó GPU FFT kísérletben a futásidő 45,10 másodpercről 9,62 másodpercre csökkent. Ebben a konkrét tesztben a rekonstruált képek és a 30 ellenőrzött szegmentáció képpontosan egyeztek a korábbi eredménnyel.

### Könyvtárverziók összehasonlítása

A szerző az új verzió futásidejének és numerikus eltéréseinek közös vizsgálatát kérte.

```text
Compare the current implementation and the NanoJ-mimicking variant
using NanoPyx 2.0. Does the newer release improve their execution times?
Assess whether the GPU FFT implementation can be optimized further.
```

A szerző a meglévő és a NanoJ-mimic változat mellett az újabb NanoPyx-kiadás vizsgálatát is kérte. A Codex külön folyamatokban vizsgálta az 1.0.0, 1.3.1, 2.0.0 és 2.0.3 kiadásokat. Az összehasonlításhoz öt, lektinekkel befogott vezikulákat tartalmazó képrégiót használtak. Minden változat ugyanazt a 256 × 256 képpontos bemenetet és a 10–99. képkockákat kapta. A nagyítás 5, a sugár 2,5, az érzékenység 6,5 volt; az időbeli összesítés átlagolással történt. A táblázatban a „natív” a könyvtár beépített Fourier-változatát jelenti; a „GPU FFT” az általunk vizsgált gyorsított megvalósítást.

| Megvalósítás | Átlagos idő ROI-nként |
|---|---:|
| NanoPyx 1.0.0, a meglévő interpolációval | 1,47 s |
| NanoPyx 2.0.3, a meglévőhöz hasonló interpolációval | 3,68 s |
| NanoPyx 1.3.1, natív Fourier-változat | 45,10 s |
| NanoPyx 2.0.0, natív Fourier-változat | 48,90 s |
| NanoPyx 2.0.3, natív Fourier-változat | 31,19 s |
| NanoPyx 2.0.3, GPU komplex FFT, újrafelhasználás nélkül | 11,84 s |
| NanoPyx 2.0.3, GPU komplex FFT, újrafelhasználással, 2 képkocka | 7,58 s |
| NanoPyx 2.0.3, GPU komplex FFT, újrafelhasználással, 10 képkocka | 4,57 s |
| NanoPyx 2.0.3, GPU valós FFT, újrafelhasználással, 10 képkocka | 4,23 s |

Az újrafelhasználás a már előkészített GPU-környezet megtartását jelenti; a 2 és 10 képkocka pedig az egyszerre feldolgozott csomag mérete. A **komplex FFT** általános számalakkal dolgozik, míg a **valós FFT** kihasználja, hogy a bemeneti kép valós értékű. A két változat eredményét ezért külön is ellenőrizték. A **makropixel-korrekció** az interpolációhoz kapcsolódó, ismétlődő rácsmintázat mérséklését szolgálja; ezt az eSRRF [módszertani publikációja](https://www.nature.com/articles/s41592-023-02057-w) is tárgyalja.

A futásidőtáblázat a rekonstrukciót, az időbeli átlagolást és a tömörített képexportot méri; a Fourier-változatok makropixel-korrekciót is tartalmaznak. Az importálás és a bemenet betöltése nincs benne. Az 1.0.0 változat nem tartalmazza a használt korrekciós API-t. A régebbi, 500 képkockát rekonstruáló üzemi futás 9,40 másodperces ideje nem vethető össze közvetlenül ezekkel a 90 képkockás mérésekkel.

A 2.0.0 változatnál nem jelentkezett gyorsulás. A 2.0.3 natív Fourier-változata az 1.3.1-hez képest körülbelül 31%-kal gyorsabb lett, de a valós FFT-re áttérő interpoláció a képeket is megváltoztatta. A gyorsulást és az algoritmusváltozást ezért külön eredményként szerepel.

### A GPU környezet újrafelhasználása

Az első GPU-s változat után az ismétlődő előkészítés költségét is csökkentették. Az **OpenCL** a GPU-s programok végrehajtását lehetővé tevő technológia. A számítási környezet létrehozása és a programok lefordítása időt igényel; ezt a korábbi útvonal minden kis képkockacsomagnál megismételte.

A Codex olyan gyorsítótárat készített, amely egy futáson belül újra felhasználja a már előkészített környezeteket és lefordított programokat. A tárolt elemeket az eszköz és a fordítási beállítások alapján különíti el. A képeken végzett matematikai műveletek ebben a lépésben nem változtak; a fölöslegesen megismételt előkészítés ideje csökkent.

A képkockacsomag méretét is tesztelték. A 2.0.0 tízképkockás Fourier-próbája OpenCL-hibával leállt; a hibakezelés további próbálkozásai rekurzív hibába futottak. A hiba reprodukciójához külön folyamatban, ismételt próbálkozások nélkül futtatták a kis tesztet. A 2.0.3-ban a tízképkockás csomagok már végigfutottak a vizsgált mintákon.

Az új kiadás a natív futásidő csökkentése mellett nagyobb csomagmérettel is ellenőrzött gyorsított változatot tett lehetővé. Nem kezelték viszont bizonyítottként, hogy ez minden bemeneten vagy GPU-n stabil lesz.

### A történeti referencia visszakeresése

A sebességmérést követő feladat a gyorsított eredmény ellenőrzése volt a tényleges mérési adatokon.

```text
Evaluate segmentation on the PEV samples using the current implementation,
the NanoJ-mimicking variant, and the optimized GPU FFT version.
Compare the results against the reconstructed wireframe references
and generate image grids to illustrate the differences.
```

A szerző azonosította a referencia lehetséges forrását. A korábbi objektumhatárok Excel-munkafüzetekben, koordinátalistaként szerepeltek, visszaállításukat notebook végezte. A Codex feladata a korábbi kód és a kapcsolódó adatok megkeresése volt. Ebből állította vissza a **címkézett maszkokat**: olyan képeket, amelyek minden objektum képpontjainak külön azonosítót adnak.

A visszaállításnál a Codex azt is ellenőrizte, hogy ugyanott vannak-e az objektumok a különböző fájlokban. Az Excel-határvonalak a történeti intenzitásképhez mindkét tengelyen +6 képpontos, egy régebbi Python-maszkhoz +10 képpontos eltolással illeszkedtek. A referencia használatához a koordinátarendszerek egyeztetése is szükséges volt. Tíz PEV képrégión összesen 10 411 objektumot használtak. Ezek történeti, modellsegített szegmentációk, nem függetlenül, teljesen kézzel készített referenciajelölések. Az új képek igazítását a képi jel alapján végezték, nem az objektumhatárokhoz optimalizálták.

### Szegmentációs és képminőségi ellenőrzés

A szerző a rekonstrukciók összehasonlítását a korábban legjobbnak talált szegmentációs módszerrel, azonos PEV mintákon kérte. Ennek megfelelően rögzítették a **SevenUp** nevű, a projektben használt szegmentáló modellt, a legalább 40 képpontos objektumterületet és a 0,35%-os történeti relatív küszöböt. A küszöb azt szabályozza, mennyire fényes jelből indulhat objektumkijelölés. Ugyanezzel a területkorláttal a **Global-LOO** szabályt is tesztelték: ez a kép fényességéből, egy közös szorzóval számít küszöböt. A LOO (leave-one-out) ellenőrzéskor egy-egy képrégió kimarad az illesztésből, majd azon vizsgáljuk a szabály működését. Az összehasonlításban a korábban meghatározott szabályokat használták, nem kerestek utólag külön kedvező küszöböt minden változathoz.

A felismert objektumokat a referenciaobjektumokhoz párosították, egy-egy objektumot legfeljebb egyszer felhasználva. A párosítás legalább **0,5-ös IoU-t** (intersection over union) igényelt: a két objektum közös területének el kellett érnie az egyesített területük felét. A helyesen párosított objektum TP, a pár nélküli felismerés FP, a fel nem ismert referenciaobjektum FN. A **precízió** a felismerések helyességét, a **visszahívás** a referenciaobjektumok megtalálási arányát méri; az **F1** ezek harmonikus átlaga.

A táblázat F1-értékei a visszaállított határvonalakkal való geometriai egyezést mérik. Ez külön feladat a kolokalizációtól, amikor azt vizsgáljuk, ugyanazon objektumhoz tartozik-e jel két mérési eljárásban. Az **SMLM** (single-molecule localization microscopy) egyes fluoreszcens jelölők helyét határozza meg; ebben az összehasonlításban viszont az Excel-határvonalak szolgáltak referenciaként. Az átmérő **MAE-je** a párosított objektumok átmérőkülönbségének átlagos abszolút értéke nanométerben. A feladathoz illő, több szempontot lefedő értékelés fontosságát a [Metrics Reloaded ajánlásai](https://www.nature.com/articles/s41592-023-02151-z) is tárgyalják.

| Rekonstrukció a történeti küszöbbel | F1 | Párosított nyers átmérő MAE |
|---|---:|---:|
| Elmentett történeti NanoJ kép | 93,78% | 9,24 nm |
| Repositoryban használt rekonstrukció | 86,46% | 27,85 nm |
| Natív NanoJ-mimic, makropixel-korrekcióval | 87,21% | 27,47 nm |
| Gyorsított GPU komplex FFT, korrekcióval | 87,21% | 27,47 nm |
| Gyorsított GPU valós FFT, korrekcióval | 87,22% | 27,52 nm |

A Global-LOO szabállyal a meglévő változat F1-e 87,69%, a korrekció nélküli natív és GPU komplex FFT-é 87,53%, a GPU valós FFT-é 87,65% volt. A gyorsítás nem oldotta meg a történeti referencia és a jelenlegi feldolgozás közötti teljes eltérést.

A PEV csoporton a natív és a gyorsított komplex FFT TP-, FP-, FN- és F1-értékei mindkét küszöbszabálynál megegyeztek. A 40 maszk-összehasonlításból azonban négyben volt képpontszintű eltérés, és hét objektum alakja különbözött. Az összesített detektálási pontosság megmaradt, miközben néhány objektumhatár módosult.

![Rekonstrukciók és szegmentációk összehasonlítása](images/segmentation-grid.png)

Azonos képkivágás a történeti, a meglévő és a gyorsított rekonstrukciókból. A cián kontúr a visszaállított Excel-referencia, a narancs kontúr az adott képen kapott szegmentáció.

A képminőséget két eltérő szempontból vizsgálták. Az **SSIM** a két kép helyi szerkezetének, fényességének és kontrasztjának hasonlóságát méri; nagyobb érték jelent jobb egyezést. A mutató eredeti leírása [Wang és munkatársai](https://utw10503.utweb.utexas.edu/publications/2004/zwang_ssim_ieeeip2004.pdf). A **normalizált RMSE** a képpontonkénti intenzitáseltérés összesített mértéke; kisebb érték jelent jobb egyezést. A történeti képhez viszonyított átlagos SSIM 0,96788-ról 0,97057-re nőtt, a normalizált RMSE 0,02523-ról 0,02426-ra csökkent a korrigált komplex FFT-vel. Az értékeket illesztés és képenkénti intenzitásnormalizálás után számolták; önmagukban nem bizonyítanak jobb optikai felbontást.

A történeti fájlnevek érzékenység 5-re utaltak, ezért ezt külön kontrollként is tesztelték. Az intenzitáskép hasonlósága javult, de a történeti küszöbbel mért F1 84,37%-ra romlott. A látvány és a szegmentációs pontosság így külön értékelési szempont maradt.

![Képminőségi összehasonlítás](images/image-quality-grid.png)

Három ROI azonos képkivágásai és intenzitáskülönbségei. Az összehasonlításhoz a képeket intenzitás alapján illesztették, majd külön normalizálták; a különbségtérkép nem önmagában vett felbontásmérés.

### Ellenőrzés az eredeti NanoJ-eSRRF pluginnal

A szerző a gyorsított Python-változat mellett az eredeti NanoJ-eSRRF futtatását is kérte azonos mintákon, a jelenlegi szegmentációval. A vizsgálat a Python-megvalósítás szerepét elemezte a történeti eredményektől való eltérésben.

```text
Reconstruct the PEV images with the original NanoJ-eSRRF plugin,
then apply the current segmentation methods and compare the results
with the historical reference.
```

A Codex a [hivatalos NanoJ-eSRRF](https://github.com/HenriquesLab/NanoJ-eSRRF) 1.1 Java-pluginját használta, a frissítési forrásból származó binárissal. A plugin nem módosult: a Codex egy külön indítóprogramot készített, amely grafikus felület nélkül futtatja, betölti a képsorozatot, és menti az eredményképet. A felhasznált fájlokat ellenőrzőösszegekkel rögzítették, hogy a vizsgálat később ugyanazzal a változattal megismételhető legyen.

Az első teszt tíz PEV képrégió 10–99. képkockáit használta, ötszörös nagyítással és 2,5-ös sugárral. A **FHT** (fast Hartley transform) itt a plugin Fourier-alapú interpolációs ágának neve; a kimenet az egyes képkockák rekonstrukcióinak átlaga volt. Intenzitássúlyozást használtak, képelmozdulás-korrekciót nem. A NanoJ csak egész érzékenységet fogad el, ezért 5, 6 és 7 értékeket teszteltünk a NanoPyx 6,5-ös beállítása körül. A plugin ezen az ágon kihagyja a makropixel-korrekciót, ezért kívülről sem adtak hozzá.

Az eredmény nem igazolta, hogy önmagában az eredeti plugin visszaadja a történeti képeket. Global-LOO küszöbbel és legalább 40 képpontos objektumterülettel az F1 71,59%, 83,96% és 86,46% volt az 5, 6 és 7 érzékenységnél; a meglévő NanoPyx ugyanezen képkockatartományban 87,69%-ot adott. A történeti 0,35%-os küszöb mellett NanoJ 6-tal 86,44% F1-et és 24,39 nm párosított átmérőhibát kaptak. A plugin átlagos futásideje 4,63 másodperc volt képrégiónként.

A forráskód összevetése egy lényeges különbséget is feltárt. A NanoJ előbb interpolálja az intenzitásképet, majd ezen számítja a fényességgradiensét. A korábbi NanoPyx 1.3.1 előbb a natív képpontrácson számít gradienseket, majd azokat külön interpolálja. **A „NanoJ-mimic” közelítés. A hasonló név és paraméterek nem bizonyítanak azonos számítási sorrendet vagy eredményt.**

### A képkockatartomány pontosítása

A szerző jelezte, hogy a történeti feldolgozás valószínűleg a `10:500` tartományt használta. Ez Python-jelöléssel a 10–499. képkockákat, összesen 490 felvételt jelent. A szerző a vizsgálat megismétlését kérte mindkét rendszerrel.

```text
Repeat the comparison on all ten PEV ROIs using frames 10:500,
which was likely the historical processing window.
Evaluate both the original NanoJ and the NanoPyx implementations.
```

A Codex újrafuttatta a rekonstrukciókat, miközben a referenciahatárokat, a szegmentáló modellt és a kiértékelési szabályokat megtartotta. A történeti tartományt a korábbi fájlokból nem lehetett függetlenül igazolni, ezért ezt valószínű beállításként, nem bizonyított eredetadatként kezelték.

A hosszabb képsorozat jelentősen javította az egyezést. Az alábbi eredmények ugyanazon tíz képrégiót, egy-egyértelmű IoU ≥0,5 párosítást, Global-LOO küszöböt és legalább 40 képpontos objektumterületet használnak. A GPU FFT sorok makropixel-korrekció nélküli képekre vonatkoznak.

| Rekonstrukció, 490 képkocka | Precízió | Visszahívás | F1 | Átlagos idő/ROI |
|---|---:|---:|---:|---:|
| Meglévő NanoPyx, érzékenység 6,5 | 92,76% | 88,08% | 90,36% | 8,66 s |
| Eredeti NanoJ, érzékenység 6 | 91,51% | 90,25% | 90,87% | 23,95 s |
| Optimalizált komplex GPU FFT, érzékenység 6,5 | **94,42%** | 88,62% | **91,43%** | 20,87 s |
| Optimalizált valós GPU FFT, érzékenység 6,5 | 94,31% | 88,44% | 91,28% | 18,96 s |

A meglévő NanoPyx F1-e 87,69%-ról 90,36%-ra, az eredeti NanoJ 6-é 83,96%-ról 90,87%-ra, a komplex GPU FFT-é 87,53%-ról 91,43%-ra javult. Ezek továbbra is a történeti SRRF-határvonalakhoz való geometriai egyezést mérik, nem SMLM-kolokalizációt.

A futásidők nem tartalmazzák a bemenet betöltését, a szegmentációt és a kiértékelést. A NanoJ idejében benne van az inicializálás és a TIFF-mentés, de a Java indítása nincs. A NanoPyx FFT-idők közösen tartalmazzák a korrekciót és a korrigált, illetve korrekció nélküli kép mentését. Ezért az időoszlop mért feldolgozási költséget mutat, nem az egyes algoritmusok minden részletében azonos körülmények között mért sebességrangsorát. A korábbi 11,2-szeres gyorsulást továbbra is a lassú Python-közelítéshez kell viszonyítani.

### A történeti mérések és a szegmentációs pontosság külön ellenőrzése

A legjobb F1-et adó beállítás nem ugyanaz, mint amelyik legjobban visszaadja a történeti átlagos átmérőt és intenzitást. A 490 képkockás, történeti 0,35%-os küszöbű, legalább 40 képpontos objektumterületű vizsgálat ezt jól mutatta:

| Eredmény | Objektum/ROI | Átlagos átmérő | Intenzitásmutató | F1 |
|---|---:|---:|---:|---:|
| Történeti Excel-referencia | 1 041,1 | 319,75 nm | 1,5461 | — |
| Eredeti NanoJ, érzékenység 5 | 969,6 | 320,25 nm | 1,5606 | 89,24% |
| Komplex GPU FFT, érzékenység 5 | 980,5 | 329,31 nm | 1,5908 | 91,10% |

Az intenzitásmutató az objektumon belül összegzett, minimum–maximum szerint normalizált fényesség négyzetgyöke. Dimenzió nélküli képi jellemző, nem molekulaszám. A tulajdonságok átlagai a képrégiónkénti átlagokból származnak.

Az eredeti NanoJ átlagos átmérője +0,50 nm-rel tért el az Excel-referenciától, az objektumszám viszont 71,5-tel alacsonyabb volt képrégiónként. Az egyes párosított objektumok átmérőjének átlagos abszolút hibája 17,23 nm maradt. A közel azonos átlag nem bizonyít egyenként egyező méréseket. A komplex GPU FFT párosított átmérőhibája ennél a beállításnál 14,47 nm volt.

A korábban elmentett történeti képek újraszegmentálása továbbra is 93,78% F1-et és 9,24 nm párosított átmérőhibát adott. A hosszabb tartomány az eltérés jelentős részét megmagyarázta, de nem reprodukálta teljesen ezt a kontrollt. A 0,35%-os küszöb sem javult minden érzékenység mellett: a több képkocka önmagában nem garantált jobb eredményt.

A Codex elkészítette és lefuttatta az összehasonlítást, a történeti képkockatartományt a szerző azonosította valószínű beállításként. A pontosítás külön vizsgálatot eredményezett, amely az algoritmusazonosság kérdése mellett a bemeneti képsorozat szerepét is értékelte.

![NanoJ és NanoPyx összehasonlítása 490 képkockán](images/nanoj-490-frame-grid.png)

A 490 képkockás vizsgálat példaképrácsa. Az oszlopok a történeti képet, a meglévő NanoPyx-változatot, három eredeti NanoJ-beállítást és a komplex GPU FFT-t mutatják. A sorok a küszöböt és a minimális objektumterületet változtatják. A narancs kontúr az Excel-referencia, a zöld kontúr a jelenlegi szegmentáció.

### Az MI munkájának ellenőrzése

A szerző határozta meg a szükséges összehasonlításokat és a rendelkezésre álló referenciát. A Codex megkereste a kapcsolódó kódot, elkészítette a módosításokat, lefuttatta a méréseket és összefoglalta az eredményeket. A szerző a gyorsítás után az új kiadások tesztjét, majd a PEV objektumhatárokkal és a képminőséggel való összevetést kérte. Így az ellenőrzés fokozatosan túlment a futásidő mérésén.

| Szerzői követelmény vagy hozzájárulás | A Codex által elvégzett munka | Ellenőrzési szempont |
|---|---|---|
| A lassulás okának és a gyorsítás lehetőségeinek vizsgálata | Futásidőmérés, a Fourier-interpoláció GPU-ra helyezése | A gyorsítás a valóban költséges műveletet érintette-e? |
| Az új NanoPyx-kiadás összehasonlítása a meglévő változatokkal | Elkülönített verziótesztek ugyanazon bemeneteken | A frissítés gyorsabb-e, és megváltoztatja-e a képet? |
| Annak felidézése, hogy az objektumhatárok Excelben, koordinátákként szerepelnek | Régi kód és munkafüzetek keresése, maszkok visszaállítása | Megtalálható és helyesen illeszthető-e a történeti referencia? |
| PEV szegmentáció, referencia-egyezés, képminőség és példaábrák kérése | Közös kiértékelés és összehasonlító képrácsok | A gyorsabb rekonstrukció megőrzi-e a végső mérési eredményeket? |
| Az eredeti Java NanoJ-plugin külön tesztjének kérése | Elkülönített indítóprogram, eredet- és verzióellenőrzés, közös szegmentáció | Valóban reprodukálja-e a Python-közelítés az eredeti megvalósítást? |
| A valószínű történeti 10:500 képkockatartomány felidézése | A tíz ROI újrafuttatása 490 képkockával NanoJ és NanoPyx alatt | Mennyit magyaráz meg a feldolgozott képsorozat hossza az eltérésből? |

A munka közben három túl erős következtetést kellett elkerülni. A gyorsabb új verzió nem bizonyult automatikusan egyenértékűnek. Az öt lektinmintán kapott képpontos egyezés nem volt általánosítható ellenőrzés nélkül a PEV mintákra. A képi hasonlóság javulása pedig nem jelentett automatikusan jobb objektumhatárokat.

A Fourier-megvalósításokat 46 szintetikus és konstans képes esettel ellenőrizték. A GPU-környezet gyorsítótárának két tesztje a különböző eszközök és fordítási beállítások elkülönítését vizsgálta. A PEV auditban hét célzott teszt futott sikeresen, és 400 ROI-szintű kiértékelési sort, valamint 100 képminőségi sort ellenőriztek. Az összehasonlító ábrák ugyanazokat a képkivágásokat mutatják minden változatnál.

A végeredmény a lassú Python-közelítés körülbelül tizenegyszeres gyorsítása, majd ennek ellenőrzése az eredeti NanoJ-pluginnal és hosszabb képsorozatokkal. A 490 képkockás vizsgálatban a legjobb friss szegmentációs F1-et az optimalizált komplex GPU FFT adta, 91,43%-kal. A történeti NanoJ képek teljes reprodukálása továbbra is külön probléma maradt. A mérési feltételeket és az ellenőrizendő állításokat a szerző rögzítette. A referencia és a képkockatartomány pontosítása határozta meg a további vizsgálatokat.

## Források és kapcsolódó eredmények

- [A BME AUT esettanulmány-sablonja](https://bmeaut.github.io/snippets/snippets/1000_MIEsettanulmanySablon/) és [az esettanulmányok gyűjteménye](https://bmeaut.github.io/snippets/mieset.html).

- [NanoPyx forráskód és projektleírás](https://github.com/HenriquesLab/NanoPyx).

- Saját mérési eredmények: öt lektin ROI verzió-összehasonlítása; tíz PEV ROI vizsgálata 90 és 490 képkockával, az eredeti NanoJ-eSRRF 1.1 pluginnal és több NanoPyx-változattal.

- A GPU Fourier-interpoláció, az OpenCL újrafelhasználás és a mérőszkriptek a projektben külön kísérleti kódként szerepelnek. Az eredmények nem egy általánosan publikált NanoPyx-kiadás teljesítményígéretei.

A bemutatott számszerű eredmények ellenőrizhető exportjai:

- [Verziónkénti futásidők](data/release-summary.csv)

- [Összesített PEV szegmentációs mutatók](data/pooled-summary.csv)

- [Eredeti NanoJ 90 képkockás vizsgálata](data/original-nanoj-90-frame-summary.csv)
- [490 képkockás szegmentációs összehasonlítás](data/nanoj-nanopyx-490-frame-summary.csv)
- [490 képkockás futásidők](data/nanoj-nanopyx-490-frame-runtime.csv)

### Módszertani publikációk

- Gustafsson és munkatársai: [Fast live-cell conventional fluorophore nanoscopy with ImageJ through super-resolution radial fluctuations](https://doi.org/10.1038/ncomms12471). Az SRRF alapmódszere.

- Laine és munkatársai: [High-fidelity 3D live-cell nanoscopy through data-driven enhanced super-resolution radial fluctuation](https://www.nature.com/articles/s41592-023-02057-w). Az eSRRF, a Fourier-interpoláció és a rekonstrukciós műtermékek háttere.

- [Efficiently accelerated bioimage analysis with NanoPyx, a Liquid Engine-powered Python framework](https://www.nature.com/articles/s41592-024-02562-6), Nature Methods. A NanoPyx keretrendszer bemutatása.

- Cooley és Tukey: [An algorithm for the machine calculation of complex Fourier series](https://research.ibm.com/publications/an-algorithm-for-the-machine-calculation-of-complex-fourier-series). Az FFT klasszikus algoritmusa.

- Wang és munkatársai: [Image quality assessment: from error visibility to structural similarity](https://utw10503.utweb.utexas.edu/publications/2004/zwang_ssim_ieeeip2004.pdf). Az SSIM képminőségi mutató.

- [Metrics reloaded: recommendations for image analysis validation](https://www.nature.com/articles/s41592-023-02151-z), Nature Methods. A feladathoz illeszkedő kiértékelési mutatók kiválasztása.

Ezek a publikációk a módszertani hátteret adják. A fenti futásidők és egyezési mutatók a saját kísérleteinkből származnak.
