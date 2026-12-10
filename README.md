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

---

## Podpora in avtorji

Za vsa vprašanja in podporo smo dosegljivi na e-poštnem naslovu: **esport@gmail.com**

**Avtorji:**
- Beno Zupanc
- Marko Hlačar
- Elisabeth Sambolec

*Zahvaljujemo se vsem, ki ste kakorkoli pripomogli pri izdelavi spletne trgovine s športno opremo.*


