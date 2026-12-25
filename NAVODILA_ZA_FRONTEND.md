# Marko in Liza: navodila za delo na frontendu

**Cilj:** razumeti mapo `frontend/`, dodati novo stran in dodati prevod.
Koraka 1 in 2 zaženeta trgovino, koraki 3–5 pa pokažejo, kako jo spreminjata.

Tri vrste datotek imajo različne naloge:

| Datoteka | Kaj urejata v njej? |
| --- | --- |
| HTML | Vsebino strani: naslove, gumbe, obrazce in prostor za izdelke. |
| CSS | Videz: barve, velikosti, razmike in razporeditev. |
| JavaScript | Dogajanje: pridobivanje izdelkov in odzive na klike. |

**Backend** je del projekta, ki skrbi za podatke, uporabnike in
naročila. **Frontend** je stran, ki jo vidi kupec. Povezujeta se prek naslovov,
kot je `/api/products/`; takšnemu vmesniku rečemo **API**.

## 1. Odprita projekt

1. Od Bena pridobita najnovejšo mapo projekta `Vaja_RPO`, ki vsebuje mapo `backend`.
   Dogovorite se, katero kopijo uporabljate, da ne začneta s staro različico.
2. Za urejanje uporabita **Visual Studio Code (VS Code)**.
3. V njem izberita **File → Open Folder** in odprita mapo `Vaja_RPO`.
4. Levo morata videti mapi `backend` in `frontend` ter datoteko `README.md`.
5. To datoteko z navodili lahko odpreta v predogledu s **Ctrl + Shift + V**.

Ob prvi pripravi naj Beno pomaga z namestitvijo Pythona in knjižnic projekta.
Mape `.venv` ne kopirajta med različnimi računalniki ali med Windows in Ubuntu.
To je lokalna mapa s programi, ki jih backend potrebuje.

## 2. Zaženita backend

V VS Code izberita **Terminal → New Terminal**. Spodaj se odpre prostor za ukaze.
Vsako vrstico vnesita posebej in pritisnita **Enter**. Oznak za začetek in konec okvirčka ne kopirajta.

### Če uporabljata Windows / PowerShell

Naslednji ukazi predpostavljajo, da je terminal v mapi `Vaja_RPO`:

```powershell
cd backend
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo --users
.\.venv\Scripts\python.exe manage.py runserver
```

Če `.venv` še ne obstaja, najprej skupaj z Benom v mapi `backend` izvedita:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Nato ponovita ukaze `migrate`, `seed_demo` in `runserver`. Ukaz `cd backend` izvedeta samo,
če sta še v glavni mapi projekta. Če namestitev ne uspe, Benu pošljita besedilo napake.

### Če uporabljata Ubuntu / WSL z že pripravljenim okoljem

Iz glavne mape `Vaja_RPO` uporabita te ukaze namesto ukazov za Windows:

```bash
cd backend
./.venv/bin/python manage.py migrate
./.venv/bin/python manage.py seed_demo --users
./.venv/bin/python manage.py runserver
```

Ukaz `seed_demo --users` napolni bazo s testnimi izdelki in računi. Računa in testne kartice
so opisani v [glavnem README](README.md#testna-računa).

**Preverjanje:** v brskalniku odprita [http://localhost:8000/](http://localhost:8000/).
Videti morata trgovino ESport s kategorijami in izdelki.
Podatke, ki jih stran dobi od backenda, vidita na naslovu
[http://localhost:8000/api/products/](http://localhost:8000/api/products/).
Če tam vidita samo `[]`, backend deluje, vendar nima izdelkov. Zaženita `seed_demo --users`.

Terminal naj ostane odprt. Strežnik ustavita s **Ctrl + C**. Ob naslednjem delu ga
spet zaženita z ukazom `runserver`. Beseda `localhost` pomeni vajin računalnik,
zato mora backend delovati na računalniku, na katerem odpirata stran.

## 3. Spoznajta mapo `frontend/`

```text
frontend/
├── index.html            začetna stran
├── pages/                vse druge strani
├── css/                  videz
├── js/                   dogajanje
├── marko-jeziki/         prevodi: sl.json, en.json, es.json
├── marko-slike/          fotografije kategorij
└── slike/izdelki/        ilustracije izdelkov (SVG)
```

Django postreže vse te datoteke na naslovu `http://localhost:8000/`. Datoteka
`frontend/pages/izdelki.html` je zato na naslovu `http://localhost:8000/pages/izdelki.html`.

### Skupne datoteke

Te datoteke uporablja vsaka stran. Pred spremembo se dogovorita, ker sprememba vpliva na celo trgovino.

| Datoteka | Kaj naredi? |
| --- | --- |
| `js/esport-ogrodje.js` | Izpiše glavo, meni in nogo. Zapisani so samo tukaj, zato jih v HTML ne kopirajta. |
| `js/esport-api.js` | Kliče backend s funkcijo `apiZahteva` in oblikuje ceno, datum in kartico izdelka. |
| `js/marko-jezik.js` | Naloži prevode in zamenja jezik. |
| `js/marko-dostopnost.js` | Zamenja barvno temo. |
| `js/esport-kosarica.js` | Edina bere in spreminja košarico. |
| `css/esport.css` | Barve vseh treh tem, glava, noga, gumbi in obrazci. |
| `css/marko-trgovina.css` | Začetna stran, seznam izdelkov in podrobnosti izdelka. |

Posamezna stran ima lahko še svojo skripto in svoj CSS. Primer: `pages/poslovalnice.html`
uporablja `js/poslovalnice.js` in `css/poslovalnice.css`.

## 4. Dodajta novo stran in prevod

Za vajo dodajta stran s seznamom kategorij. Vsako datoteko shranita s **Ctrl + S**.

### Korak A: HTML

Ustvarita `frontend/pages/kategorije.html`. V imenu datoteke uporabita samo male črke brez šumnikov, besede pa ločita z vezajem.

```html
<!DOCTYPE html>
<html lang="sl">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Kategorije | ESport</title>

    <link rel="stylesheet" href="../css/esport.css">
    <link rel="stylesheet" href="../css/marko-trgovina.css">
    <script src="../js/esport-ogrodje.js" defer></script>
    <script src="../js/esport-api.js" defer></script>
    <script src="../js/marko-jezik.js" defer></script>
    <script src="../js/marko-dostopnost.js" defer></script>
    <script src="../js/esport-kosarica.js" defer></script>
    <script src="../js/kategorije.js" defer></script>
</head>

<body class="marko-trgovina-stran">

<header id="esport-glava"></header>

<main class="marko-vsebina esport-sirina">
    <h1 data-prevod="kategorije">Kategorije izdelkov</h1>
    <p data-prevod="kategorije_opis">Izberite šport.</p>
    <p id="kategorije-stanje" class="esport-stanje" aria-live="polite" hidden></p>
    <ul id="kategorije-seznam"></ul>
</main>

<footer id="esport-noga"></footer>

</body>
</html>
```

- Skripte naj ostanejo v tem vrstnem redu. `esport-ogrodje.js` mora biti prva, skripta strani zadnja.
- Glava in noga ostaneta prazni. Napolni ju `esport-ogrodje.js`.
- Vsaka stran ima natanko en `<main>`.

### Korak B: prevod

Vsako besedilo v HTML ima oznako `data-prevod="kljuc"`. Ključ poiščemo v datotekah z jeziki.
Ključ `kategorije` že obstaja, ključ `kategorije_opis` pa je nov. Dodajta ga v **vse tri** datoteke v mapi `marko-jeziki`:

| Datoteka | Nova vrstica |
| --- | --- |
| `sl.json` | `"kategorije_opis": "Izberite šport.",` |
| `en.json` | `"kategorije_opis": "Choose a sport.",` |
| `es.json` | `"kategorije_opis": "Elija un deporte.",` |

Najlažje jo dodata takoj za vrstico `"kategorije"`. Za vsako vrstico razen zadnje mora biti vejica.
Za besedilo znotraj vnosnega polja uporabita `data-prevod-placeholder="kljuc"`.
Če besedilo nastavi JavaScript, uporabita `prevod("kljuc")`.

### Korak C: JavaScript

Ustvarita `frontend/js/kategorije.js`:

```javascript
const seznamKategorijStrani = document.getElementById("kategorije-seznam");
const stanjeKategorij = document.getElementById("kategorije-stanje");

async function naloziKategorije() {
    try {
        const kategorije = await apiZahteva("/categories/");
        seznamKategorijStrani.replaceChildren(...kategorije.map(kategorija => {
            const povezava = document.createElement("a");
            povezava.href = "izdelki.html?kategorija=" + kategorija.slug;
            povezava.textContent = kategorija.name;
            const vrstica = document.createElement("li");
            vrstica.append(povezava);
            return vrstica;
        }));
        stanjeKategorij.hidden = true;
    } catch (napaka) {
        stanjeKategorij.hidden = false;
        stanjeKategorij.textContent = prevod("podatki_napaka") + " " + napaka.message;
    }
}

// Ob zamenjavi jezika naložimo prevedena imena
document.addEventListener("esport-jezik", naloziKategorije);

// Prvo nalaganje počaka na prevode
jezikNalozen.then(naloziKategorije);
```

- Podatke iz baze vpišita s `textContent`, nikoli z `innerHTML`. Tako tuje besedilo ne more zagnati kode.
- Besed `name` in `slug` ne prevajajta. Tako se imenujejo podatki, ki jih pošlje backend.
- Imena spremenljivk naj bodo drugačna kot v skupnih datotekah. Vse skripte strani si delijo ista imena.

### Korak D: povezava v meniju

Meni je v datoteki `js/esport-ogrodje.js`. Pod vrstico, ki v navigaciji izpiše poslovalnice, dodajta:

```javascript
        ${povezavaMenija("pages/kategorije.html", "kategorije", "Kategorije izdelkov")}
```

Prvi podatek je pot, drugi ključ prevoda, tretji slovensko besedilo.

## 5. Preverita svojo stran

1. Odprita **[http://localhost:8000/pages/kategorije.html](http://localhost:8000/pages/kategorije.html)**.
   Videti morata glavo trgovine, naslov, opis in šest kategorij.
2. Zamenjajta jezik in temo. Naslov, opis in imena kategorij se morajo prevesti.
3. Zožita okno brskalnika in preverita, da se stran ne pomika vstran.
4. V mapi `backend` zaženita preverjanje prevodov. V Windows uporabita `.\.venv\Scripts\python.exe` namesto `./.venv/bin/python`.

```bash
./.venv/bin/python manage.py test apps.stores.test_frontend
```

Test ne uspe, če jeziki nimajo istih ključev ali če stran uporablja ključ, ki ga ni. Testi v brskalniku
(glejta [README](README.md#testiranje)) poleg tega odprejo vse strani v mapi `pages/` in preverijo angleške prevode.

**Uporabljajta naslov na vratih 8000.** Datoteke ne odpirajta
z dvoklikom ali prek razširitve Live Server na vratih 5500. Stran in backend morata biti
na istem naslovu, sicer prijava, piškotki in košarica ne delujejo.

Če je bila stran samo za vajo, na koncu odstranita obe novi datoteki, vrstico v meniju in ključ v vseh treh jezikih.
Pred urejanjem iste datoteke se dogovorita, kdo jo spreminja.

## Podatki iz backenda

| Kaj želita prebrati? | Klic |
| --- | --- |
| Vsi aktivni izdelki | `apiZahteva("/products/")` |
| Kategorije | `apiZahteva("/categories/")` |
| Izdelki kategorije | `apiZahteva("/products/?category_slug=tek")` |
| Iskanje | `apiZahteva("/products/?search=" + encodeURIComponent(besedilo))` |
| Košarica prijavljenega kupca | `apiZahteva("/cart/")` |
| Naročila prijavljenega kupca | `apiZahteva("/orders/")` |
| Poslovalnice | `apiZahteva("/stores/")` |

Naslovi imajo po imenu poti zaključno poševnico `/`. Funkcija `encodeURIComponent` pravilno pošlje presledke in šumnike.

Za pošiljanje podatkov dodajta metodo in podatke:

```javascript
await apiZahteva("/auth/login/", { metoda: "POST", podatki: { email, password } });
```

Funkcija `apiZahteva` sama doda zaščitni žeton CSRF. Ob napaki vrže izjemo: `napaka.status` je številka
napake, `napaka.message` pa besedilo za kupca. Koda 403 pri branju košarice ali naročil pomeni, da kupec ni prijavljen.
Košarico spreminjajta samo prek `js/esport-kosarica.js`.
Gesel ne shranjujta v HTML, JavaScript ali localStorage.

Za slovenščino API uporablja **`sl`**. Backend vrne prevode izdelkov, če so vneseni.
Prevode gumbov in menijev hrani frontend v mapi `marko-jeziki`.

Ko bosta potrebovala več, odprita [seznam vseh API-jev](http://localhost:8000/api/docs/)
ob zagnanem backendu. Datoteka `backend/openapi.yaml` opisuje podatke, ki jih API
pričakuje in vrača. Ne urejajta je ročno, ker nastane z ukazom.

## Če kaj ne deluje

| Kaj vidita? | Kaj preverita? |
| --- | --- |
| Brskalnik se ne more povezati. | Ali terminal še teče in ali je zagnan `runserver`? |
| Napaka 404 pri strani. | Ali datoteka res leži v mapi `frontend/pages/` in ali je ime v naslovu enako? |
| Stran nima barv ali glave. | Ali so poti do datotek v `<head>` pravilne? Strani v mapi `pages/` potrebujejo `../`. |
| Seznam ostane prazen. | Pritisnita F12, odprita Console in poglejta rdečo napako. |
| Besedilo ostane slovensko. | Ali ima element oznako `data-prevod` in ali je ključ v vseh treh jezikih? |
| Nobeno besedilo se ne prevede. | V datoteki z jezikom verjetno manjka vejica ali narekovaj. Poglejta Console. |
| Spremembe niso vidne. | Shranita s Ctrl + S in osvežita s Ctrl + F5. |
| Ni izdelkov. | Zaženita `seed_demo --users`. |
| Napaka 403 pri prijavi ali košarici. | Preverita, ali sta prijavljena in ali uporabljata naslov `localhost:8000`. |
| Ukaz za Python ne deluje. | Preverita izbrani terminal, mapo in pripravo `.venv` skupaj z Benom. |

Benu pošljita **naslov strani, kaj sta kliknila in točno besedilo napake**.
Podatke v bazi in nastavitve backenda naj ureja Beno, da se lahko vidva osredotočita na stran.

### Dodatna razlaga za pripravo okolja

Ta vodič uporablja Django `runserver` z razvojnimi nastavitvami (`DJANGO_DEBUG=true`, privzeto).
Django takrat sam postreže mapo `frontend/`. Brez razvojnega načina je ne postreže,
razen če je nastavljena spremenljivka `SERVE_FRONTEND=true`.
To je lokalni način dela, ne navodilo za objavo strani.
Meni za odpiranje terminala je opisan v
[navodilih za terminal v VS Code](https://code.visualstudio.com/docs/terminal/basics).
