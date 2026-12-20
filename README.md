# Vaja_RPO

## Spletna trgovina s športno opremo

Izdelava kompletne spletne trgovine s športno opremo za pedagoške namene, pri predmetu RPO na RST MAG FIŠ UNM.

## Funkcionalnosti

Funkcionalnosti se delijo na **obvezne** (ocena 6) in **neobvezne** (ocena >6)

### Obvezne
- [x] Začeti README
- [ ] Uporabniki: prijava, registracija in profil, pozabljeno geslo
- [ ] Produkti: seznam produktov, meni, opisi, informacije o produktih
- [ ] Naročila: pregled preteklih naročil, oddajanje naročila, prekinitev naročila
- [ ] košarica
- [ ] izbira jezika
- [ ] dokumentacija
- [ ] podatkovna baza
### Neobvezne
- seznam poslovalnic
- ocene in mnenja o produktu
- slike produktov

## Izdelava
### Back-end
Glavni jezik bo **Python** ...
#### Server
**Django** za serviranje..

#### Baza podatkov
SQLite in/ali Postgre za bazo podatkov..

### Front-End
HTML, CSS, Javascript. Javascript je dovolj močan za vse funkcionalnosti. Framework bi bil overkill.


## Dokumentacija back-enda

- [Zagon in navodila za povezavo front-enda](backend/README.md)
- [OpenAPI pogodba](backend/openapi.yaml)
- [Poročilo o implementaciji in preverjanju](backend/IMPLEMENTATION_REPORT.md)


## Za Marka in Lizo: začetek dela na frontendu

[Preprosta navodila v slovenščini — HTML, CSS in JavaScript](NAVODILA_ZA_FRONTEND.md)

## Marko – Razvoj frontenda (2. razvojni cikel)

V drugem razvojnem ciklu sem se osredotočil na razvoj
uporabniškega vmesnika spletne trgovine s športno opremo.

### Opravljene naloge

- Izdelava glavne strani spletne trgovine.
- Izdelava navigacijskega menija.
- Prikaz seznama izdelkov.
- Prikaz cen in opisov izdelkov.
- Dinamični prikaz podrobnosti posameznega izdelka.
- Oblikovanje uporabniškega vmesnika s CSS.
- Prilagajanje postavitve različnim velikostim zaslona.
- Testiranje prikaza izdelkov in navigacije.
- Priprava poročila drugega razvojnega cikla.

### Uporabljene tehnologije

- HTML – struktura spletnih strani.
- CSS – oblikovanje uporabniškega vmesnika.
- JavaScript – dinamični prikaz podatkov.
- Visual Studio Code – razvojno okolje.
- Git in GitHub – nadzor različic in skupinski razvoj.

### Struktura mojih datotek

frontend/
├── index.html
├── css/
│   └── marko-trgovina.css
├── js/
│   └── marko-izdelek.js
└── pages/
    └── izdelek.html

### Delovanje prikaza izdelkov

Na glavni strani so trenutno prikazani trije testni
izdelki z imenom, ceno in kratkim opisom.

Ob kliku na podrobnosti izdelka se prek URL-ja prenese
ID izdelka. JavaScript prebere ID, poišče ustrezen
izdelek in dinamično prikaže njegove podatke.

Za vse izdelke se uporablja ena skupna HTML-stran,
s čimer se zmanjša podvajanje programske kode.

### Testiranje

Delovanje spletne strani sem preverjal lokalno
z uporabo razširitve Live Server v VS Code.

Preveril sem prikaz vseh treh testnih izdelkov
in pravilnost prikaza njihovih podrobnosti.

### Sodelovanje

Pri razvoju frontenda sem sodeloval z Lizo.
Uskladila sva strukturo datotek in barvno shemo.
Uporabljala sva ločene CSS in JavaScript datoteke,
da zmanjšava možnost konfliktov pri razvoju.

### Načrt tretjega razvojnega cikla

- Povezovanje frontenda z backendom prek REST API-ja.
- Pridobivanje dejanskih podatkov o izdelkih.
- Implementacija izbire jezika.
- Dodajanje slik izdelkov.
- Nadaljnje testiranje in dokumentiranje.

Trenutno frontend uporablja testne podatke.
Povezava z backendom je predvidena v naslednjem
razvojnem ciklu.