# Marko – Razvoj frontenda spletne trgovine ESport

## Drugi razvojni cikel

V drugem razvojnem ciklu sem se osredotočil na razvoj
osnovnega uporabniškega vmesnika spletne trgovine
s športno opremo.

### Opravljene naloge

- Izdelava začetne strani spletne trgovine.
- Izdelava navigacijskega menija.
- Prikaz treh testnih izdelkov.
- Prikaz cen in opisov izdelkov.
- Dinamični prikaz podrobnosti posameznega izdelka.
- Oblikovanje uporabniškega vmesnika s CSS.
- Prilagajanje postavitve različnim velikostim zaslona.
- Testiranje prikaza izdelkov in navigacije.
- Priprava poročila drugega razvojnega cikla.

### Delovanje prikaza izdelkov

V drugem razvojnem ciklu so bili na začetni strani
prikazani trije testni izdelki z imenom, ceno in opisom.

Ob kliku na podrobnosti izdelka se je prek URL-ja
prenesel ID izdelka. JavaScript je prebral ID,
poiskal ustrezen izdelek in prikazal njegove podatke.

Za vse izdelke je bila uporabljena ena skupna HTML-stran,
s čimer se je zmanjšalo podvajanje programske kode.

## Tretji razvojni cikel

V tretjem razvojnem ciklu sem nadgradil uporabniški
vmesnik spletne trgovine, dodal kategorije športne
opreme ter implementiral večjezičnost in možnosti
prilagoditve barvnih tem.

### Opravljene naloge

#### Nadgradnja spletne trgovine

- Prenova začetne strani spletne trgovine.
- Preimenovanje spletne trgovine v ESport.
- Nadgradnja navigacijskega menija.
- Ohranjanje enotne barvne sheme in oblikovanja.
- Dodajanje šestih kategorij športne opreme:
  - Nogomet
  - Košarka
  - Fitnes
  - Tek
  - Pohodništvo
  - Kolesarjenje
- Dodajanje naslovnih slik kategorij.
- Prilagoditev postavitve različnim velikostim zaslona.

#### Večjezičnost

- Implementacija izbire jezika na začetni strani.
- Podpora trem jezikom:
  - Slovenščina
  - Angleščina
  - Španščina
- Izdelava ločenih JSON datotek za prevode.
- Dinamično spreminjanje besedila s pomočjo JavaScripta.
- Shranjevanje izbranega jezika z localStorage.
- Priprava skupne funkcije za uporabo prevodov
  na ostalih podstraneh.

#### Dostopnost spletne trgovine

- Implementacija izbire barvne teme.
- Podpora trem barvnim temam:
  - Običajna tema
  - Visokokontrastna tema
  - Monokromatska tema
- Uporaba CSS spremenljivk za spreminjanje barv.
- Shranjevanje izbrane teme z localStorage.
- Dodajanje vidne označitve elementov pri navigaciji
  s tipkovnico.
- Priprava osnov za izboljšanje dostopnosti
  spletne trgovine.

## Uporabljene tehnologije

- HTML – struktura spletnih strani.
- CSS – oblikovanje uporabniškega vmesnika,
  odzivne postavitve in barvne teme.
- JavaScript – dinamični prikaz podatkov,
  spreminjanje jezika in barvnih tem.
- JSON – shranjevanje prevodov.
- localStorage – shranjevanje uporabnikovih nastavitev.
- Visual Studio Code – razvojno okolje.
- Live Server – lokalno testiranje spletne strani.
- Git in GitHub – nadzor različic in skupinski razvoj.

## Struktura mojih datotek

```text
frontend/
├── index.html
├── css/
│   └── marko-trgovina.css
├── js/
│   ├── marko-izdelek.js
│   ├── marko-jezik.js
│   └── marko-dostopnost.js
├── marko-jeziki/
│   ├── sl.json
│   ├── en.json
│   └── es.json
├── marko-slike/
│   ├── nogomet.jpg
│   ├── kosarka.jpg
│   ├── fitnes.jpg
│   ├── tek.jpg
│   ├── pohodnistvo.jpg
│   └── kolesarjenje.jpg
├── pages/
│   └── izdelek.html
└── readme.marko.md
```

## Testiranje

Delovanje spletne strani sem preverjal lokalno
z uporabo razširitve Live Server v VS Code.

V drugem razvojnem ciklu sem preveril prikaz testnih
izdelkov in njihovih podrobnosti.

V tretjem razvojnem ciklu sem preverjal:

- Pravilnost prikaza začetne strani.
- Prikaz naslovnih slik kategorij.
- Delovanje navigacijskega menija.
- Dinamično spreminjanje jezika.
- Delovanje visokokontrastne barvne teme.
- Sočasno uporabo izbranega jezika in barvne teme.

Med razvojem sem odpravil napake pri relativnih poteh
do datotek, zapisovanju JSON prevodov in uporabi CSS
pravil za različne velikosti zaslonov.

## Sodelovanje

Pri razvoju frontenda sodelujem z Lizo.
Uskladila sva strukturo datotek in barvno shemo
spletne trgovine.

Uporabljava ločene CSS in JavaScript datoteke,
da zmanjšava možnost konfliktov pri skupinskem razvoju.

Opravljene spremembe shranjujem na GitHub
v razvojno vejo frontend.

## Trenutno stanje projekta

Začetna stran spletne trgovine vsebuje šest kategorij
športne opreme, izbiro jezika in izbiro barvne teme.

Večjezičnost in barvne teme so implementirane
na začetni strani ter pripravljene za vključitev
na ostale podstrani.

Povezava z Django backendom in prikaz dejanskih
izdelkov še nista dokončana.

## Načrt nadaljnjega razvoja - 4. cikel

- Izdelava skupne strani za prikaz kataloga izdelkov.
- Dodajanje sedmih izdelkov v vsako kategorijo.
- Prikaz skupno 42 športnih izdelkov.
- Implementacija iskanja in filtriranja izdelkov.
- Povezovanje frontenda z Django REST API.
- Pridobivanje dejanskih podatkov o izdelkih.
- Razširitev večjezičnosti na ostale podstrani.
- Razširitev barvnih tem na ostale podstrani.
- Nadaljnje testiranje funkcionalnosti in dostopnosti.
- Dokumentiranje opravljenega dela.