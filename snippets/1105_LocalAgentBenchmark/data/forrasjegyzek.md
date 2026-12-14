# Forrásjegyzék és ellenőrzési határok

A jelen ellenőrzés archivált adatok feldolgozása és forrásolvasás volt; nem új benchmark.

## A fő eredmények eredete

| Állítás | Megőrzött forrás | Mostani ellenőrzés |
|---|---|---|
| 18 próba, két modell, három feladat, három mag | local-agent-performance.json: manifest, runs | Mind a 18 rekordból újraszámolva, modellenként és feladatonként |
| 6/9 kódellenőrzés mindkét modellnél | runs: continuation vagy initial, evaluation.correct | Mindig a végső jelölt értéke, nem a két próbálkozás legjobbikának kiválasztása |
| 3/9 és 0/9 teljes átadás | runs.accepted; run.py elfogadási logika | Együtt szükséges: review_ready, documentation_updated, evaluation.correct |
| 15 folytatás, 325,98 s | runs.continuation.result.elapsed_seconds | Hat Devstral és kilenc Qwen-folytatás összegzése |
| 62,35 és 27,12 s medián | runs.total_local_seconds | Kilenc-kilenc érték mediánja, folytatásokkal és sikertelen próbákkal |
| 662,98 és 233,73 s helyi összidő | runs.total_local_seconds | Modellenként összegezve; együtt 896,71 s |
| 42,3 és 107,2 token/s | Minden initial és continuation result.usage | Összes generated_tokens / összes generation_seconds; nem a hívásonkénti sebességek átlaga |
| 952,90 s teljes mérési idő | study_seconds | A tárolt érték két tizedesre kerekítve; nem tisztán emberi vagy Codex-review idő |
| 141 072 időzítőállítás, 10 003 C-eset, 2448 dekódereset | Archivált run.py, controls.json, próbánkénti evaluation | Ellenőrzőkód és tárolt eredmény áttekintve; új végrehajtás nélkül |
| Két vezérlőszoftver-hiba | stale-feedback-reproduction.json, context-feedback-reproduction.json | A reprodukciók és lifecycle.py működésének összevetése |
| 78 teszt, Ruff, futtatási és elemzőpróbák sikere | environment.json és eredeti mérési jelentés | Történeti eredmény, most nem futtatott teszt |

A tárolt fájlok eredeti gyűjtőcsomagja: `local-agent-performance.zip`. Ez a befagyasztott mérőkódot, a kontrollokat és mind a 33 munka eredményét megőrizte. A 33 munka 18 kezdő próbát és 15 folytatást jelent, nem 33 független mérési feladatot.

## Az előzménykísérletek

- `devstral-paired-prompts.json`: öt azonos magú pár; mindkét ágban 5/5 látható átadás, 0/5 teljes helyesség. A rövid prompt referenciapontszámai 20, 20, 20, 20, 19; a kibővítetté 19, 16, 19, 18, 19. A rövid négy párban jobb, egyben azonos.
- `devstral-delimiter-recovery.json`: öt újrafuttatás; a kijelölt hiba 4/5 esetben javult; referenciapontszámok 19, 21, 18, 18, 20. A forrásbeszélgetés következő review-ja mind az öt változatban reprodukálta a 66 bájtos határ megsértését ezer dekódolt, escape-elt bájttal. Ez a későbbi vizsgálat nem része a korábbi 21 kategória pontszámának.
- `supervised-agents.json` és kapcsolódó ZIP: a folytatás, a csak olvasó munkatér és az új dekóderinvariánsok ellenőrzései. A külön, sikeres időzítő-folytatás nem számít új teljes átadásnak a későbbi 18 próbás mérésben.
- `engineering-registry-rerun.json`, a forrásbeszélgetés és a projekt modell-/elemződokumentációja: az eszközhívás-kompatibilitás és az elemzők hozzáadásának előzménye. A korai Qwen2.5-modellek nem azonosak a végső mérés Qwen3-Coder modelljével.

## Emberi döntések és MI-hozzájárulások

A fő forrásbeszélgetés címe „Find efficient encoded LLM memory”. Az érdemi felhasználói kérések és eredményfordulók áttekintése a kezdeti memóriaötlettől a rögzített mérésig megtörtént.

A felhasználó kérte a meglévő infrastruktúra vizsgálatát és a prototípust; a modellnyilvántartást és eszköz-kompatibilitási ellenőrzést; az iteratív javítást és a statikus elemzőket; a romló eredmény magyarázatát; az öt páros futást; a hiányzó elfogadási teszt beépítését; a használhatóság és a felügyelet felülvizsgálatát; majd a megvalósítást és teljesítménymérést. A Codex részletes vizsgálati módszereket és kódot készített, futtatott, valamint feltárta a megmaradó hibákat. A tanulmány nem tulajdonítja a felhasználónak az összes ellenőrzőteszt kézi megírását.

## Elolvasott működési és szerkezeti dokumentumok

- A helyi munkatérben nem volt AGENTS.md vagy `.workspace-memory/instructions.md`; a megadott felhasználói utasításokat alkalmaztam.
- A prototípus: AGENTS.md, README.md, docs/design.md, docs/supervised-agents.md; az archivált mérési jelentés és run.py; a jelenlegi lifecycle.py érintett részei. A forrásolvasáskor a távoli forrástár tiszta, HEAD `48df202` volt. A mérés korábbi, rögzített alapja `70f631c79264b3cf8dc37282574bfcc42d8ef67a`.
- A szerkezethez a Service Monitor teljes Markdown-tanulmánya, az Accounting Service teljes index.md/HTML-változata és a NanoPyx teljes Markdown-változata, valamint szerkesztési beszélgetéseik releváns kérései. Átvett szerkesztési elv: konkrét cél, érthető technikai háttér, felhasználói döntések, szerkesztett promptok, képaláírások, ellenőrzött eredmények és külön korlátok. Más tanulmányok eredményei nem szolgálnak a mostani mérés bizonyítékául.

## A csomag és az anonimizálás

A `data/probak.csv` mind a 18 próba fő számait tartalmazza, az `osszefoglalo.json` pedig a belőlük újraszámolt mutatókat. A nyers nyomokat és eredeti privát gépútvonalakat a publikálható csomag nem másolja át. Az eredeti bizonyítékcsomagok a tulajdonosnál maradnak. Nincs hálózati hozzáférés vagy modellfuttatás a csomag megnyitásakor.

A három PNG-ábra újonnan készült: dokumentált működési séma és két, a megőrzött adatokból készített grafikon. A grafikonok nem tartalmaznak kitalált mérést. A séma nem állít automatikus elfogadást vagy a forrástár automatikus módosítását.

A dokumentum saját publikációs fájlokat hozott létre. A prototípus kódját, a korábbi tanulmányokat és a gyűjtemény közös indexét nem módosította.
