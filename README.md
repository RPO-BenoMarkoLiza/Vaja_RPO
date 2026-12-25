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

![Testi](https://img.shields.io/badge/testi-76%20%2B%2041%20v%20brskalniku-2E9E5B)
![API](https://img.shields.io/badge/API-22%20poti-476FDE)
![Jeziki](https://img.shields.io/badge/jeziki-SL%20%C2%B7%20EN%20%C2%B7%20ES-476FDE)
![Status](https://img.shields.io/badge/status-6.%20razvojni%20cikel-orange)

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

**ESport** je spletna trgovina s športno opremo, izdelana za pedagoške namene. Kupec brska po kategorijah in izdelkih,
napolni košarico, odda naročilo in ga plača s testno kartico ali ob dostavi. Nato spremlja naročilo do dostave in
odda oceno izdelka. Izbere lahko jezik in barvno temo strani. Zaposleni obdelujejo naročila v administraciji.

Plačilo je **simulirano**. Trgovina ne sprejema pravih kartic in ne pošilja podatkov nobenemu ponudniku plačil.

Projekt razvijamo po agilnem pristopu v **razvojnih ciklih**: naloge vodimo na tabli GitHub Project, jih ocenjujemo z metodo
**Planning Poker**, večje naloge razčlenimo na podnaloge, vsako spremembo pa pred združitvijo pregleda drug član skupine.

## Funkcionalnosti

Funkcionalnosti se delijo na **obvezne** (ocena 6) in **neobvezne** (ocena > 6).
✅ pomeni, da funkcionalnost deluje v kodi. Cikli 4–6 še čakajo na pregled in združitev v `main`;
stanje posameznih nalog je v dokumentu [Spremljanje razvoja po Scrumu](docs/SCRUM.md).

| Funkcionalnost | Vrsta | Backend | Frontend |
| --- | --- | :---: | :---: |
| Podatkovna baza | obvezna | ✅ | – |
| Uporabniki: registracija, prijava, pozabljeno geslo, profil | obvezna | ✅ | ✅ |
| Produkti: meni, seznam, opisi, informacije | obvezna | ✅ | ✅ |
| Izbira jezika (SL, EN, ES) | obvezna | ✅ | ✅ |
| Košarica: spustna košarica v glavi in stran košarice | obvezna | ✅ | ✅ |
| Naročila: oddaja, pregled preteklih, preklic | obvezna | ✅ | ✅ |
| Dokumentacija | obvezna | ✅ | ✅ |
| Ocene in mnenja o produktu: prikaz in obrazec | neobvezna | ✅ | ✅ |
| Slike produktov: vsak izdelek ima svojo ilustracijo | neobvezna | ✅ | ✅ |
| Seznam poslovalnic z izbiro kraja in povezavo na zemljevid | neobvezna | ✅ | ✅ |
| Simulirano plačilo: testna kartica ali plačilo ob dostavi | dodatno | ✅ | ✅ |
| Sledenje naročilu: časovnica s časom vsakega koraka | dodatno | ✅ | ✅ |
| Obdelava naročil v administraciji Django | dodatno | ✅ | – |
| Iskanje brez strešic, razvrščanje, filter zaloge | dodatno | – | ✅ |
| Barvne teme (običajna, visok kontrast, monokromatska) | dodatno | – | ✅ |

## Posnetki zaslona

| Seznam izdelkov | Podrobnosti izdelka z ocenami |
| --- | --- |
| <img src="docs/slike/izdelki_sl.jpg" alt="Seznam izdelkov" width="420"> | <img src="docs/slike/izdelek.jpg" alt="Podrobnosti izdelka" width="420"> |
| **Košarica** | **Blagajna** |
| <img src="docs/slike/kosarica.jpg" alt="Košarica" width="420"> | <img src="docs/slike/blagajna.jpg" alt="Blagajna" width="420"> |
| **Naročilo s časovnico** | **Obdelava naročil v administraciji** |
| <img src="docs/slike/narocilo.jpg" alt="Naročilo s časovnico" width="420"> | <img src="docs/slike/administracija.jpg" alt="Obdelava naročil v administraciji" width="420"> |
| **Visokokontrastna tema** | **Angleški jezik** |
| <img src="docs/slike/domov_kontrast.jpg" alt="Visokokontrastna tema" width="420"> | <img src="docs/slike/izdelki_en.jpg" alt="Trgovina v angleščini" width="420"> |
| **Poslovalnice** | **Profil s podatki za dostavo** |
| <img src="docs/slike/poslovalnice.jpg" alt="Seznam poslovalnic" width="420"> | <img src="docs/slike/profil.jpg" alt="Profil uporabnika" width="420"> |
| **Dokumentacija API (Swagger)** | |
| <img src="docs/slike/swagger_novo.jpg" alt="Poti za naročila v Swaggerju" width="420"> | |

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
python manage.py seed_demo --users   # testni izdelki, poslovalnice, računa, ocene in naročila
python manage.py runserver
```

Nato odpri **<http://localhost:8000/>**.

Dokler cikli 4–6 niso združeni v `main`, je najnovejša različica v veji `6-cikel`. Po kloniranju zaženi `git switch 6-cikel`.

| Naslov | Vsebina |
| --- | --- |
| <http://localhost:8000/> | spletna trgovina |
| <http://localhost:8000/admin/> | administracija za zaposlene |
| <http://localhost:8000/api/docs/> | interaktivna dokumentacija API (Swagger, potrebuje internet) |

### Testna računa

| Vloga | E-pošta | Geslo |
| --- | --- | --- |
| Kupec | `demo@esport.si` | `DemoEsport2026!` |
| Zaposleni (administracija) | `admin@esport.si` | `AdminEsport2026!` |

Računa ustvari ukaz `seed_demo --users`. **Gesli sta javni, zato sta računa samo za predstavitev na lastnem računalniku.**
Račun zaposlenega nastane le v razvojnem načinu (`DJANGO_DEBUG=true`, privzeto).
Če razvojni način kasneje izklopiš, račun z znanim geslom ostane v bazi. Pred objavo ga izbriši ali mu spremeni geslo.

### Testne kartice

Vnesi poljuben prihodnji datum in poljubne tri števke CVC. Druge številke trgovina zavrne.

| Številka | Izid |
| --- | --- |
| `4242 4242 4242 4242` | plačilo uspe |
| `4000 0000 0000 0002` | kartica je zavrnjena |
| `4000 0000 0000 9995` | na kartici ni dovolj sredstev |

### Testna naročila in obstoječa baza

`seed_demo --users` ustvari štiri naročila: dostavljeno, preklicano, odposlano in neplačano.
Ustvari jih **samo, če kupec `demo@esport.si` še nima naročil in ima prazno košarico**. Sicer izpiše
`Demo orders skipped: demo@esport.si already has cart items or orders.` in naročil ne spreminja.

Če bazo že imaš in želiš testna naročila, začni z novo bazo. Staro bazo **preimenuj in jo obdrži kot varnostno kopijo**:

1. Ustavi strežnik s **Ctrl + C**.
2. V mapi `backend` premakni datoteko `db.sqlite3` v mapo `.local` pod novim imenom. Git te mape ne spremlja.
   Izberi ime, ki v mapi še ne obstaja, da ne prepišeš starejše kopije.
3. Ustvari novo bazo in znova zaženi strežnik.

```bash
mkdir .local                                  # samo prvič
mv db.sqlite3 .local/db-pred-predstavitvijo.sqlite3
python manage.py migrate
python manage.py seed_demo --users
python manage.py runserver
```

### Zagon brez razvojnega načina

Privzete nastavitve so namenjene razvoju. Z `DJANGO_DEBUG=false` velja:

- `DJANGO_SECRET_KEY` je obvezen. Brez njega se aplikacija ne zažene.
- Django ne streže mape `frontend/`, razen če nastaviš `SERVE_FRONTEND=true`.
- Piškotka za sejo in CSRF potujeta samo po HTTPS.
- `seed_demo --users` ne ustvari računa zaposlenega.

Podrobnosti so v [navodilih za backend](backend/README.md#password-recovery-and-configuration).

## Uporaba

- **Brskanje:** na začetni strani izberi kategorijo ali odpri *Izdelki*. Izdelke lahko filtriraš in razvrstiš. Na seznamu se rezultati spreminjajo že med tipkanjem.
- **Račun:** *Registracija* zahteva le e-poštni naslov in geslo. Po prijavi so v meniju *Račun* na voljo *Moj profil*, *Moja naročila* in *Odjava*.
- **Nakup:** *Dodaj v košarico* zahteva prijavo. Na blagajni preveri naslov in izberi način plačila. S kartico plačaš na strani naročila.
- **Zavrnjena kartica:** naročilo ostane odprto, zato lahko poskusiš z drugo kartico.
- **Preklic:** kupec lahko prekliče naročilo, dokler ga trgovina ne začne obdelovati. Zaloga se vrne, plačilo s kartico pa se zabeleži kot vrnjeno.
- **Mnenje:** prijavljen kupec odda eno oceno in mnenje za vsak izdelek.
- **Pozabljeno geslo:** v razvoju se e-pošta izpiše v terminal strežnika; povezava odpre stran za vnos novega gesla.
- **Jezik in tema:** izbira na vrhu strani se shrani v brskalnik in velja tudi ob naslednjem obisku.
- **Obdelava naročil:** v administraciji odpri *Orders*, označi naročila in izberi dejanje: *Označi kot v obdelavi*, *Označi kot poslano*, *Označi kot dostavljeno* ali *Prekliči in vrni izdelke na zalogo*.
- **Urejanje izdelkov:** v administraciji odpri *Products*. Ceno in aktivnost lahko spremeniš kar na seznamu, zalogo pa na strani posameznega izdelka. Tam urejaš tudi prevode.

## Struktura projekta

```text
Vaja_RPO/
├── backend/
│   ├── apps/
│   │   ├── accounts/   # uporabniki, prijava, profil, jezik
│   │   ├── catalog/    # kategorije, izdelki, ocene, ukaz seed_demo
│   │   ├── cart/       # košarica
│   │   ├── orders/     # naročila, plačila, zgodovina naročila
│   │   └── stores/     # poslovalnice
│   ├── config/         # nastavitve in URL-ji
│   ├── e2e/            # testi v brskalniku (Playwright)
│   ├── openapi.yaml    # pogodba API
│   └── README.md       # podrobna navodila za backend
├── frontend/
│   ├── index.html      # začetna stran
│   ├── pages/          # izdelki, košarica, blagajna, naročilo, poslovalnice, profil ...
│   ├── js/             # skupno ogrodje, klici API-ja in skripte posameznih strani
│   ├── css/            # esport.css (skupne barve in gradniki) in slogi strani
│   ├── marko-jeziki/   # prevodi vmesnika (sl, en, es)
│   ├── marko-slike/    # fotografije kategorij
│   └── slike/izdelki/  # ilustracije izdelkov (SVG)
└── docs/
    ├── POROCILA.md     # poročila članov po ciklih
    ├── PREDSTAVITEV.md # scenarij za petminutno predstavitev
    ├── SCRUM.md        # spremljanje razvoja po ciklih
    └── slike/          # posnetki zaslona
```

## REST API

Vse poti so pod `/api/`. Celoten opis je v [Swaggerju](http://localhost:8000/api/docs/) in v [`backend/openapi.yaml`](backend/openapi.yaml).

| Področje | Poti |
| --- | --- |
| Uporabniki | `auth/csrf/`, `auth/register/`, `auth/login/`, `auth/logout/`, `auth/me/`, `auth/password/change/`, `auth/password/reset/`, `auth/password/reset/confirm/`, `auth/language/` |
| Katalog | `categories/`, `products/`, `products/{id}/`, `products/{id}/reviews/` |
| Košarica | `cart/`, `cart/items/`, `cart/items/{id}/` |
| Naročila | `orders/`, `orders/{id}/`, `orders/{id}/pay/`, `orders/{id}/cancel/` |
| Poslovalnice | `stores/`, `stores/{id}/` |

Za klice iz brskalnika uporabi skupni modul [`frontend/js/esport-api.js`](frontend/js/esport-api.js):

```javascript
const izdelki = await apiZahteva("/products/?category_slug=tek");
await apiZahteva("/auth/login/", { metoda: "POST", podatki: { email, password } });
```

## Testiranje

```bash
cd backend
python manage.py test          # 76 testov zalednega dela
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py spectacular --file openapi.yaml --validate --fail-on-warn
```

Testi v brskalniku potrebujejo še knjižnico Playwright in brskalnik Chromium:

```bash
pip install -r requirements-dev.txt
python -m playwright install chromium
python manage.py test e2e --pattern "e2e_*.py"   # 41 testov v brskalniku
```

Testi uporabljajo svojo začasno bazo. Datoteke `db.sqlite3` ne spreminjajo.

- **Zaledni del:** registracija in prijava, zaščita CSRF, profil, ponastavitev gesla, košarica, oddaja, plačilo, obdelava in
  preklic naročil z zalogo, prevodi, ocene, poslovalnice, testni podatki in streženje frontenda.
- **Brskalnik:** iskanje in filtri, spustna košarica, blagajna, zavrnjena kartica, časovnica naročila, mnenja, poslovalnice,
  profil, angleški prevodi na vseh straneh in visokokontrastna tema.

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

Cikli 4–6 so v kodi končani. Čakajo še na pregled in združitev v `main`.

### 🔍 4. cikel – nakup in plačilo
- [x] Stran košarice, gumb »Dodaj v košarico« in števec v meniju
- [x] Blagajna: naslov, način plačila, obrazec za kartico
- [x] Simulirano plačilo s testnimi karticami, plačilo ob dostavi, vračilo ob preklicu
- [x] Moja naročila, podrobnosti in preklic
- [x] Avtomatski testi v brskalniku

### 🔍 5. cikel – sledenje naročilom in prenova videza
- [x] Stanja naročila, obdelava v administraciji in časovnica za kupca
- [x] Obrazec za oceno in mnenje
- [x] Stran s poslovalnicami
- [x] Prenova videza, spustna košarica, iskanje, razvrščanje in filter zaloge
- [x] Enoten meni, prevodi in teme na vseh straneh
- [x] Slika za vsak izdelek in španski opisi

### 🔍 6. cikel – zaključek in predstavitev
- [x] Testna naročila v različnih stanjih in račun zaposlenega
- [x] Varne nastavitve zunaj razvojnega načina
- [x] Posodobljena dokumentacija in posnetki zaslona
- [x] Scenarij predstavitve
- [ ] Pregled in združitev ciklov 4–6 v `main`

## Dokumentacija

- [Scenarij predstavitve](docs/PREDSTAVITEV.md)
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
