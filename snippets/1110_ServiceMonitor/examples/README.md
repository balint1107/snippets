# Anonimizált GPU megjelenítési példa

A példa a monitor GPU-adatainak egy részhalmazát fogadja JSON formátumban.
A `gpu-sample.json` mesterséges szemléltető adat: nincsenek benne valós
gépazonosítók, címek vagy hitelesítési adatok. Nem egy új mérés eredménye.

Python 3.8 vagy újabb szükséges; külső csomag nem kell. Az `examples` könyvtárból:

```sh
python3 -B gpu_summary.py < gpu-sample.json
python3 -B -m unittest -v test_gpu_summary.py
```

Az első GPU terhelése `0%`, memóriája `1.0 / 8.0 GiB`. A másodiknak csak
hőmérséklete van (`33 °C`), így a terhelés, memória és teljesítményfelvétel
helyén `—` jelenik meg. A `null` és a hiányzó mező egyaránt ismeretlen adat.
A memóriaértékek bájtban, a hőmérséklet Celsius-fokban, a teljesítmény wattban,
a terhelés 0–100 közötti százalékban érkezik.

A segéd az értékeket megjeleníthető szöveggé alakítja, a hibás számlálókat
elérhetetlenként kezeli. Nem kapcsolódik hálózathoz, nem indít GPU-parancsot,
nem ír fájlt, nem módosít szervert. Saját gyűjtőből érkező, azonos szerkezetű
pillanatképpel is használható. Nem teljes JSON-sémavalidátor, és nem helyettesíti
a gyűjtő frissesség- vagy hozzáférés-ellenőrzését.
