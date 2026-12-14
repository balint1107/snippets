# Publikálható forrás- és ellenőrzési jegyzék

## Forrásalap

A fő fejlesztési beszélgetés kérései, korrekciói és végrehajtási kimenetei; a Pi előkészítési előzménye; a korábbi PiKVM-késleltetési beszélgetés; az USB/IP telepítési leírás, a Monitor megjelenítési dokumentációja és a tényleges megvalósítás. A történeti beszélgetés teljes kétoldalas lapozása megtörtént. A ChatGPT-előzmény néhány hosszú modellválaszát a szolgáltatás csonkolva adta vissza; az eredeti kérdések és a tulajdonosi műszaki dokumentáció szintén a források közé tartoztak.

A szerkezeti ellenőrzés alapját a Service Monitor, az Accounting Service és a NanoPyx tanulmány szövege adta. A NanoPyxhez adott felhasználói javítások alapján konkrét döntések és közérthető fogalommagyarázatok szerepelnek. Az esettanulmány nem állítja, hogy a három korábbi projektből eredményadatok lennének átemelhetők ide.

## Történeti bizonyítékok

| Állítás | Bizonyíték köre |
|---|---|
| Pi helyi USB/IP működés | Export/import ugyanazon Pi-n; Logitech azonosító és HID; helyi driver visszaállt, programozó megmaradt |
| Kétgépes Ubuntu-pilot | Hálózati import; Logitech azonosító és egér event eszköz |
| Monitor vezérlés | Autentikált Connect/Release és jogosulatlan/hibás műveletek elutasítása |
| Helyreállás | Pi exportáló szolgáltatás újraindítása utáni automatikus Ubuntu-újracsatlakozás; nem hidegindítás |
| Mac | Forráskód build és öt könyvtárteszt; listázás sikerült, virtuális vezérlő létrehozása elutasítva |
| Alkalmazásellenőrzések | 27 Python-teszt, Go tesztcsomag, frontend build; meglévő async_hooks típusellenőrzési hiba külön |

## Kiegészítő ellenőrzések

Csak olvasási műveletek a futó gépeken, a szerző kifejezett választása szerint. A Pi exportáló és az Ubuntu időzítő aktív. A dedikált segéd kért és ellenőrzött importot jelzett; a Logitech USB-azonosító és a Pi klienskapcsolata ezt alátámasztotta. A programozó külön USB- és soros eszközként jelen volt. A normál felhasználói `usbip port` helyi nyilvántartási figyelmeztetése szerepel a szövegben. Nem történt új állapotváltás, fizikailag megfigyelt input, reboot, illesztőprogram-telepítés vagy biztonságipolitika-változtatás.

Új szintetikus videó: 200 fps, két 20 ms-os eltérés; az elemző két találatot és nulla hiányt/többletet adott. A 10 ms-os ablak két hiányt és két többletet jelzett, nem nulla kilépési kóddal. Az egymást fedő mérőterületek elutasítása sikerült. Ez szoftverellenőrzés, fizikai mérési következtetés nélkül.

## Ábrák és anonimizálás

Három saját szerkesztésű magyarázó ábra készült a megvalósítás alapján: eszközök és útvonalak; kért/igazolt/ismeretlen állapot; fizikai mérési elrendezés. Nem fényképek, nem Monitor-képernyőképek és nem fizikai próba bizonyítékai. Egyedi eszközsorozatszám, magándomain, LAN-cím, kulcs, felhasználónév és helyi gépútvonal nincs a csomagban.

## Külső elsődleges források

- [Linux USB/IP protokoll](https://www.kernel.org/doc/html/latest/usb/usbip_protocol.html)
- [Deskflow](https://github.com/deskflow/deskflow)
- [usbip-macos engedélyek](https://github.com/karstx/usbip-macos#permissions)

A belső beszélgetésazonosítók és teljes helyi forrásutak a privát munkajegyzetben maradnak. A csomag megosztása nem teszi elérhetővé a magántelepítést.
