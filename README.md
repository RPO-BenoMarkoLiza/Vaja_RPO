<div align="center">

# ESport – spletna trgovina s športno opremo

Spletna trgovina s športno opremo, ki jo razvijamo pri predmetu **Razvoj programske opreme** (RST MAG, FIŠ Novo mesto).
Django REST API v ozadju, čist HTML, CSS in JavaScript na sprednji strani – brez dodatnih ogrodij.

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?logo=django&logoColor=white)
![Django REST Framework](https://img.shields.io/badge/Django%20REST%20Framework-3.18-A30000?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-baza-003B57?logo=sqlite&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![OpenAPI](https://img.shields.io/badge/OpenAPI-3.0-6BA539?logo=openapiinitiative&logoColor=white)

![Testi](https://img.shields.io/badge/testi-54%20uspe%C5%A1nih-2E9E5B)
![API](https://img.shields.io/badge/API-21%20poti-476FDE)
![Jeziki](https://img.shields.io/badge/jeziki-SL%20%C2%B7%20EN%20%C2%B7%20ES-476FDE)
![Status](https://img.shields.io/badge/status-3.%20razvojni%20cikel-orange)

<img src="docs/slike/domov.jpg" alt="Začetna stran ESport" width="820">

</div>

---

## Kazalo

- [O projektu](#o-projektu)
- [Funkcionalnosti](#funkcionalnosti)
- [Posnetki zaslona](#posnetki-zaslona)
- [Tehnologije in arhitektura](#tehnologije-in-arhitektura)
- [Hiter začetek](#hiter-začetek)
- [Uporaba](#uporaba)
- [Struktura projekta](#struktura-projekta)
- [REST API](#rest-api)
- [Testiranje](#testiranje)
- [Prispevanje](#prispevanje)
- [Načrt razvoja](#načrt-razvoja)
- [Dokumentacija](#dokumentacija)
- [Avtorji](#avtorji)

## O projektu

**ESport** je spletna trgovina s športno opremo, izdelana za pedagoške namene. Kupec lahko brska po kategorijah in izdelkih,
bere ocene drugih kupcev, si ustvari račun, uredi podatke za dostavo in izbere jezik ter barvno temo strani.
Zaledni del že podpira tudi košarico, oddajo in preklic naročil, ocene izdelkov in seznam poslovalnic.

Projekt razvijamo po agilnem pristopu v **razvojnih ciklih**: naloge vodimo na tabli GitHub Project, jih ocenjujemo z metodo
**Planning Poker**, večje naloge razčlenimo na podnaloge, vsako spremembo pa pred združitvijo pregleda drug član skupine.

## Funkcionalnosti

Funkcionalnosti se delijo na **obvezne** (ocena 6) in **neobvezne** (ocena > 6).

| Funkcionalnost | Vrsta | Backend | Frontend |
| --- | --- | :---: | :---: |
| Podatkovna baza | obvezna | ✅ | – |
| Uporabniki: registracija, prijava, pozabljeno geslo, profil | obvezna | ✅ | ✅ |
| Produkti: meni, seznam, opisi, informacije | obvezna | ✅ | ✅ |
| Izbira jezika (SL, EN, ES) | obvezna | ✅ | ✅ |
| Košarica | obvezna | ✅ | 🕓 4. cikel |
| Naročila: oddaja, pregled preteklih, preklic | obvezna | ✅ | 🕓 4. cikel |
| Dokumentacija | obvezna | ✅ | ✅ |
| Ocene in mnenja o produktu | neobvezna | ✅ | prikaz ✅, obrazec 🕓 4. cikel |
| Slike produktov | neobvezna | ✅ | kategorije ✅, posamezni izdelki 🕓 4. cikel |
| Seznam poslovalnic | neobvezna | ✅ | 🕓 4. cikel |
| Barvne teme (običajna, visok kontrast, monokromatska) | dodatno | – | ✅ |

## Posnetki zaslona

| Seznam izdelkov | Podrobnosti izdelka z ocenami |
| --- | --- |
| <img src="docs/slike/izdelki_sl.jpg" alt="Seznam izdelkov" width="420"> | <img src="docs/slike/izdelek.jpg" alt="Podrobnosti izdelka" width="420"> |
| **Visokokontrastna tema** | **Angleški jezik** |
| <img src="docs/slike/domov_kontrast.jpg" alt="Visokokontrastna tema" width="420"> | <img src="docs/slike/izdelki_en.jpg" alt="Trgovina v angleščini" width="420"> |
| **Profil s podatki za dostavo** | **Dokumentacija API (Swagger)** |
| <img src="docs/slike/profil.jpg" alt="Profil uporabnika" width="300"> | <img src="docs/slike/swagger_novo.jpg" alt="Swagger" width="420"> |

## Tehnologije in arhitektura

```text
 Brskalnik                       Django (http://localhost:8000)
┌──────────────────────┐        ┌───────────────────────────────────────┐
│ frontend/            │  JSON  │ /api/   Django REST Framework         │
│ HTML · CSS · JS      │ ─────► │   accounts · catalog · cart ·         │
│ js/esport-api.js     │ ◄───── │   orders · stores                     │      ┌────────┐
│ (seja + CSRF žeton)  │        │ /       streženje mape frontend/      │ ───► │ SQLite │
└──────────────────────┘        └───────────────────────────────────────┘      └────────┘
```

- **Backend:** Python, Django, Django REST Framework, drf-spectacular (OpenAPI/Swagger), SQLite
- **Frontend:** HTML, CSS, JavaScript (brez ogrodij – za naše potrebe bi bilo ogrodje odveč)
- **Avtentikacija:** Django seje (piškotek) in zaščita CSRF; frontend in API delujeta na istem naslovu, zato CORS ni potreben
- **Večjezičnost:** besedila vmesnika v `frontend/marko-jeziki/*.json`, imena in opisi izdelkov v bazi v treh jezikih
- **Orodja:** Visual Studio Code, Git in GitHub, GitHub Project

## Hiter začetek

Potrebuješ **Python 3.12+** in **Git**.

```bash
git clone https://github.com/RPO-BenoMarkoLiza/Vaja_RPO.git
cd Vaja_RPO/backend

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_demo --users   # testne kategorije, izdelki, poslovalnice in ocene
python manage.py runserver
```

Nato odpri **<http://localhost:8000/>**.

| Naslov | Vsebina |
| --- | --- |
| <http://localhost:8000/> | spletna trgovina |
| <http://localhost:8000/api/docs/> | interaktivna dokumentacija API (Swagger) |
| <http://localhost:8000/admin/> | administracija (račun ustvariš z `python manage.py createsuperuser`) |

## Uporaba

- **Brskanje:** na začetni strani izberi kategorijo ali odpri *Izdelki*; izdelke lahko filtriraš po kategoriji in iščeš med tipkanjem.
- **Račun:** *Registracija* zahteva le e-poštni naslov in geslo. Po prijavi se v meniju pojavita *Moj profil* in *Odjava*.
- **Testni račun** (ustvari ga `seed_demo --users`, samo za lokalni razvoj): `demo@esport.si` / `DemoEsport2026!`
- **Pozabljeno geslo:** v razvoju se e-pošta izpiše v terminal strežnika; povezava odpre stran za vnos novega gesla.
- **Jezik in tema:** izbira v meniju se shrani v brskalnik in velja tudi ob naslednjem obisku.
- **Urejanje izdelkov:** v administraciji Django (kategorije, izdelki, prevodi, zaloga, poslovalnice, ocene).

## Struktura projekta

```text
Vaja_RPO/
├── backend/
│   ├── apps/
│   │   ├── accounts/   # uporabniki, prijava, profil, jezik
│   │   ├── catalog/    # kategorije, izdelki, ocene, ukaz seed_demo
│   │   ├── cart/       # košarica
│   │   ├── orders/     # naročila
│   │   └── stores/     # poslovalnice
│   ├── config/         # nastavitve in URL-ji
│   ├── openapi.yaml    # pogodba API
│   └── README.md       # podrobna navodila za backend
├── frontend/
│   ├── index.html      # začetna stran
│   ├── pages/          # izdelki, izdelek, prijava, registracija, profil ...
│   ├── js/             # esport-api.js, marko-*.js, liza-uporabnik.js
│   ├── css/
│   ├── marko-jeziki/   # prevodi vmesnika (sl, en, es)
│   └── marko-slike/
└── docs/
    ├── POROCILA.md     # poročila članov po ciklih
    └── slike/          # posnetki zaslona
```

## REST API

Vse poti so pod `/api/`. Celoten opis je v [Swaggerju](http://localhost:8000/api/docs/) in v [`backend/openapi.yaml`](backend/openapi.yaml).

| Področje | Poti |
| --- | --- |
| Uporabniki | `auth/csrf/`, `auth/register/`, `auth/login/`, `auth/logout/`, `auth/me/`, `auth/password/…`, `auth/language/` |
| Katalog | `categories/`, `products/`, `products/{id}/`, `products/{id}/reviews/` |
| Košarica | `cart/`, `cart/items/`, `cart/items/{id}/` |
| Naročila | `orders/`, `orders/{id}/`, `orders/{id}/cancel/` |
| Poslovalnice | `stores/`, `stores/{id}/` |

Za klice iz brskalnika uporabi skupni modul [`frontend/js/esport-api.js`](frontend/js/esport-api.js):

```javascript
const izdelki = await apiZahteva("/products/?category_slug=tek");
await apiZahteva("/auth/login/", { metoda: "POST", podatki: { email, password } });
```

## Testiranje

```bash
cd backend
python manage.py test          # 54 testov
python manage.py check
python manage.py spectacular --file openapi.yaml --validate --fail-on-warn
```

Testi pokrivajo registracijo in prijavo, zaščito CSRF, profil, ponastavitev gesla, košarico, oddajo in preklic naročil
z zalogo, prevode, ocene, poslovalnice in streženje frontenda. Frontend preverjamo ročno v brskalniku (vse tri teme in jezike).

## Prispevanje

1. **Naloga na tabli.** Vsaka sprememba ima kartico v [GitHub Projectu](https://github.com/orgs/RPO-BenoMarkoLiza/projects/2)
   z oceno (Planning Poker), prioriteto, velikostjo in iteracijo. Večje naloge razčlenimo na podnaloge.
   Nalog med ciklom ne dodajamo – nove ideje gredo v backlog za naslednji cikel.
2. **Veja.** Delaj v svoji veji (`backend`, `frontend`, …), nikoli neposredno v `main`.
3. **Poimenovanje.** Svoje CSS-razrede in datoteke označi s predpono (`marko-`, `liza-`, `esport-`), da se izognemo konfliktom.
4. **Preveri.** Zaženi `python manage.py test` in stran preizkusi v brskalniku.
5. **Pull Request.** Odpri PR v `main`, v opisu poveži naloge (`Closes #41`) in kartico prestavi v *In review*.
6. **Pregled.** PR pregleda in odobri vsaj en drug član skupine; šele nato ga združimo, kartica pa gre v *Done*.

Naloga je **končana**, ko je koda združena v `main`, pregledana in je kartica v stolpcu *Done*.

## Načrt razvoja

### ✅ 1. cikel – načrtovanje
- [x] Opredelitev projekta, funkcionalnosti in časovnega okvirja
- [x] Izbira tehnologij in razvojne strategije
- [x] GitHub repozitorij, tabla GitHub Project, komunikacijski kanal
- [x] Razdelitev nalog med člane

### ✅ 2. cikel – implementacija gradnikov
- [x] Backend: podatkovna baza, REST API, avtentikacija, košarica, naročila, jeziki (42 testov)
- [x] Frontend: glavna stran, meni, prikaz izdelkov
- [x] Frontend: obrazci za registracijo, prijavo, pozabljeno geslo in profil

### ✅ 3. cikel – integracija
- [x] Povezava frontenda z backendom (izdelki, prijava, registracija, profil, jezik)
- [x] API za poslovalnice, ocene in slike; prijava z e-pošto; podatki za dostavo
- [x] Nova začetna stran ESport, izbira jezika (SL/EN/ES) in barvnih tem
- [x] 54 testov, posodobljena dokumentacija
- [ ] Seznam produktov in slike posameznih izdelkov → prenos v 4. cikel
- [ ] Košarica, pregled naročil, obrazec za oceno (frontend) → prenos v 4. cikel (bolezen)

### 🕓 4. cikel – nakupna pot
- [ ] Košarica in oddaja naročila (frontend)
- [ ] Pregled preteklih naročil in preklic
- [ ] Obrazec za oceno in mnenje
- [ ] Katalog z vsemi izdelki in njihovimi slikami
- [ ] Seznam poslovalnic, prevodi vseh podstrani
- [ ] Produkcijske nastavitve in integracijski testi

## Dokumentacija

- [Navodila za backend in seznam API-poti](backend/README.md)
- [Poročilo o implementaciji in preverjanju](backend/IMPLEMENTATION_REPORT.md)
- [Pogodba OpenAPI](backend/openapi.yaml)
- [Shema podatkovne baze](backend/docs/database/README.md)
- [Navodila za frontend (HTML, CSS, JavaScript)](NAVODILA_ZA_FRONTEND.md)
- [Spremljanje razvoja po Scrumu](docs/SCRUM.md)
- [Poročila razvojnih ciklov](docs/POROCILA.md)

## Avtorji

| | Vloga |
| --- | --- |
| **Beno Zupanc** | backend, podatkovna baza, REST API, integracija |
| **Marko Hlačar** | frontend – trgovina, meni, jeziki, barvne teme |
| **Elisabeth (Liza) Sambolec** | frontend – uporabniški računi |

Vprašanja in podpora: **esport@gmail.com**

<sub>Projekt je nastal za pedagoške namene pri predmetu Razvoj programske opreme, FIŠ Novo mesto, 2026.</sub>
