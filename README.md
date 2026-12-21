# Vaja_RPO

## Spletna trgovina s športno opremo

Izdelava kompletne spletne trgovine s športno opremo za pedagoške namene, pri predmetu RPO na RST MAG FIŠ UNM.

**Status projekta:** V izdelavi

## Opis spletne trgovine

Spletna trgovina vsebuje navigacijski meni z zavihki **Domov**, **Izdelki**, **Prijava**, **Registracija**, **Moj profil** in **Košarica**. Na začetni strani je prikazana ponudba športne opreme.

### Uporabniki: prijava, registracija in pozabljeno geslo
Uporabniki se lahko v spletni trgovini registrirajo z vnosom e-poštnega naslova, gesla in potrditve gesla. Prijavijo se z e-poštnim naslovom in geslom. Če geslo pozabijo, lahko zaprosijo za novega, pri čemer na svoj e-poštni naslov prejmejo povezavo za ponastavitev. V uporabniškem profilu je mogoče dodati ali spremeniti profilno sliko, ime, priimek, e-poštni naslov, naslov za dostavo in telefonsko številko.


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

## Poročila o razvoju

### 2. razvojni cikel – Razvoj front-enda (Marko Hlačar)

V drugem razvojnem ciklu je bil poudarek na izdelavi uporabniškega vmesnika spletne trgovine.

#### Opravljene naloge
- Izdelava glavne strani in navigacijskega menija.
- Prikaz seznama izdelkov s cenami in kratkimi opisi.
- Dinamični prikaz podrobnosti posameznega izdelka.
- Oblikovanje uporabniškega vmesnika s CSS in prilagajanje različnim velikostim zaslona (odzivni dizajn).
- Lokalno testiranje prikaza izdelkov in navigacije prek razširitve Live Server.

#### Struktura datotek
```text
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
```

#### Način delovanja in sodelovanje
- **Prikaz izdelkov:** Na glavni strani so trenutno prikazani trije testni izdelki. Ob kliku na podrobnosti se prek URL-ja prenese ID izdelka, JavaScript pa ga prebere in na enotni predlogi (`izdelek.html`) dinamično prikaže ustrezne podatke.
- **Timsko delo:** Struktura datotek in barvna shema sta usklajeni z Lizo. Uporabljajo se ločene CSS in JavaScript datoteke za preprečevanje konfliktov pri združevanju kode.

#### Načrt za 3. razvojni cikel
- Povezovanje front-enda z back-endom prek vmesnika REST API in pridobivanje dejanskih podatkov iz baze.
- Implementacija izbire jezika in dodajanje slik izdelkov.
- Nadaljnje testiranje in dopolnjevanje dokumentacije.


### 2. razvojni cikel – Razvoj front-enda (Elisabeth Sambolec)

V drugem razvojnem ciklu je bil poudarek na uporabniških straneh (registracija, prijava, pozabljeno geslo in uporabniški profil).

#### Opravljene naloge
- Priprava strukture datotek za uporabniški del front-enda.
- Izdelava HTML-obrazcev za registracijo, prijavo in ponastavitev pozabljenega gesla.
- Oblikovanje uporabniškega vmesnika in postavitev elementov s CSS.
- Priprava skript v JavaScriptu za preverjanje (validacijo) in upravljanje obrazcev.
- Začetek izdelave uporabniškega profila z možnostjo pregleda in urejanja osebnih podatkov (ime, priimek, e-poštni naslov, naslov za dostavo, telefonska številka).
- Združevanje datotek v skupno vejo `frontend` na GitHubu in odprtje zahtevka za združitev (*Pull Request*).

#### Izzivi in rešitve

| Težava | Rešitev |
| :--- | :--- |
| Možnost konfliktov pri združevanju CSS-stilov z Markovo kodo. | Uporaba specifičnih CSS-razredov (npr. `liza-uporabnik-besedilo`) in unikatnih identifikatorjev (npr. `registracija-email`). |
| Usklajevanje lastne kode s skupno strukturo projekta. | Delo v skupni veji `frontend` in uporaba zahtevkov *Pull Request* na GitHubu. |
| Nejasnosti pri delu z GitHubom (veje, `commit`, `push`, *Pull Request*). | Postopno izvajanje ukazov in sprotno preverjanje stanja repozitorija. |
| Zagon zalednega dela (Django back-end). | Vzpostavitev virtualnega okolja `.venv` in namestitev vseh potrebnih knjižnic pred zagonom. |

#### Načrt za 3. razvojni cikel
- Povezovanje front-enda z back-endom prek vmesnika REST API in pridobivanje dejanskih podatkov iz baze.
- Izdelava košarice ter dodajanje ocen in mnenja izdelkom.
- Nadaljnje testiranje in dopolnjevanje dokumentacije.


### 2. razvojni cikel – Razvoj back-enda (Beno Zupanc)

V drugem razvojnem ciklu je bil vzpostavljen celoten zaledni del (back-end) spletne trgovine s programskim vmesnikom REST API, podatkovno bazo in dokumentacijo za povezavo s front-endom.

#### Opravljene naloge
- **Uporabniki in varnost:** Implementacija registracije, prijave, odjave, urejanja uporabniškega profila, spremembe gesla ter ponastavitve pozabljenega gesla z enkratnimi povezavami (veljavnost 1 ura). Vzpostavljena je sejna avtentikacija (piškotki) in zaščita CSRF.
- **Katalog izdelkov:** Izdelava javnih končnih točk za kategorije in izdelke s podporo za filtriranje po kategorijah, iskanje po besedilu in razvrščanje (po imenu, ceni ali datumu).
- **Nakupovalna košarica in naročila:** Implementacija trajne košarice za prijavljene uporabnike (dodajanje, urejanje količin, brisanje) ter atomičnega zaključevanja nakupa s preverjanjem in odštevanjem zaloge, shranjevanjem posnetkov naročil (*snapshots*), pregledom preteklih naročil in preklicem naročila z vračilom zaloge.
- **Večjezičnost:** Podpora za jezike **EN**, **ES** in **SL** prek piškotkov in glave `Accept-Language` ter možnost prevodov kategorij in izdelkov v skrbniškem vmesniku (Django Admin).
- **Testiranje in dokumentacija:** Napisanih in uspešno opravljenih 42 avtomatiziranih testov, generirana pogodba OpenAPI (`openapi.yaml`), pripravljeni vizualni izvozi sheme podatkovne baze (DBML/SQL) ter spisana slovenska navodila za razvoj front-enda (`NAVODILA_ZA_FRONTEND.md`).

#### Ključne tehnologije in orodja
- **Zaledni sistem:** Python, Django, Django REST Framework, `drf-spectacular` (OpenAPI / Swagger).
- **Podatkovna baza:** SQLite (lokalni razvoj), sheme izvožene v DBML in SQL.

#### Načrt za 3. razvojni cikel
- Podpora ekipi pri povezovanju uporabniškega vmesnika (front-enda) z zalednim API-jem.
- Odpravljanje morebitnih napak ob integraciji, dopolnjevanje testov in končna ureditev projektne dokumentacije.

### 3. razvojni cikel – Back-end in povezava s front-endom (Beno Zupanc)

V tretjem razvojnem ciklu so bile zaključene vse odprte naloge zalednega dela in vzpostavljena povezava med front-endom in back-endom.

#### Opravljene naloge
- **Povezava front-end ↔ back-end:** Django v razvojnem načinu streže mapo `frontend/` na istem naslovu kot API (<http://localhost:8000/>), zato sejni piškotki in zaščita CSRF delujejo brez dodatnih nastavitev. Skupna datoteka `frontend/js/esport-api.js` vsebuje klic API-ja, CSRF in prikaz prijavljenega uporabnika.
- **Izdelki:** nova stran `pages/izdelki.html` (kategorije, iskanje), podrobnosti izdelka s slikami in ocenami iz baze; ob zamenjavi jezika se naložijo prevedena imena.
- **Uporabniki:** registracija in prijava z e-poštnim naslovom, pozabljeno geslo (povezava odpre obstoječo stran za novo geslo), profil s podatki za dostavo (naslov, poštna številka, pošta, telefon).
- **Nove končne točke:** seznam poslovalnic (`/api/stores/`), ocene in mnenja (`/api/products/{id}/reviews/`), filtriranje po kategoriji (`category_slug`), slike kategorij.
- **Testni podatki:** ukaz `python manage.py seed_demo --users` (6 kategorij, 18 izdelkov v treh jezikih, 3 poslovalnice, demo uporabnik in ocene).
- **Testiranje:** 54 avtomatiziranih testov (12 novih), posodobljena pogodba OpenAPI (21 poti).

#### Prenos v 4. razvojni cikel
Zaradi bolezni Lize se front-end košarice (#28), pregled starih naročil (#36) in obrazec za oceno (#45) prenesejo v 4. cikel; back-end za vse tri je že pripravljen.

---

## Podpora in avtorji

Za vsa vprašanja in podporo smo dosegljivi na e-poštnem naslovu: **esport@gmail.com**

**Avtorji:**
- Beno Zupanc
- Marko Hlačar
- Elisabeth Sambolec

*Zahvaljujemo se vsem, ki ste kakorkoli pripomogli pri izdelavi spletne trgovine s športno opremo.*


