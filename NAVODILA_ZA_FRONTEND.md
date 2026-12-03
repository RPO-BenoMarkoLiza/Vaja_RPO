# Marko in Liza: prvi koraki pri izdelavi frontenda

**Prvi cilj:** v brskalniku prikazati naslov trgovine in izdelke iz baze.
Za začetek naredita samo korake 1–5. Prijavo in košarico dodajta pozneje.

Tri vrste datotek bodo imele različne naloge:

| Datoteka | Kaj urejata v njej? |
| --- | --- |
| HTML | Vsebino strani: naslove, gumbe, obrazce in prostor za izdelke. |
| CSS | Videz: barve, velikosti, razmike in razporeditev. |
| JavaScript | Dogajanje: pridobivanje izdelkov in odzive na klike. |

**Backend** je že pripravljeni del projekta, ki skrbi za podatke, uporabnike in
naročila. **Frontend** je stran, ki jo vidi kupec. Povezujeta se prek naslovov,
kot je `/api/products/`; takšnemu vmesniku rečemo **API**.

## 1. Odprita projekt

1. Od Bena pridobita najnovejšo mapo projekta `Vaja_RPO`, ki vsebuje mapo `backend`.
   Dogovorite se, katero kopijo uporabljate, da ne začneta s staro različico.
2. Za urejanje uporabita **Visual Studio Code (VS Code)**.
3. V njem izberita **File → Open Folder** in odprita mapo `Vaja_RPO`.
4. Levo morata videti mapo `backend` in datoteko `README.md`.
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
.\.venv\Scripts\python.exe manage.py runserver
```

Če `.venv` še ne obstaja, najprej skupaj z Benom v mapi `backend` izvedita:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Nato ponovita ukaza `migrate` in `runserver`. Ukaz `cd backend` izvedeta samo,
če sta še v glavni mapi projekta. Če namestitev ne uspe, Benu pošljita besedilo napake.

### Če uporabljata Ubuntu / WSL z že pripravljenim okoljem

Iz glavne mape `Vaja_RPO` uporabita te ukaze namesto ukazov za Windows:

```bash
cd backend
./.venv/bin/python manage.py migrate
./.venv/bin/python manage.py runserver
```

**Preverjanje:** v brskalniku odprita
[http://localhost:8000/api/products/](http://localhost:8000/api/products/).
Če vidita seznam podatkov z besedami `id`, `name` in `price`, backend deluje.
Če vidita samo `[]`, deluje, vendar nima aktivnih izdelkov; Beno naj jih doda v adminu.

Terminal naj ostane odprt. Strežnik ustavita s **Ctrl + C**. Ob naslednjem delu ga
spet zaženita z ukazom `runserver`. Beseda `localhost` pomeni vajin računalnik,
zato mora backend delovati na računalniku, na katerem odpirata stran.

## 3. Ustvarita tri datoteke

V levem seznamu map odprita `backend → apps → catalog`.
Z desnim klikom in **New Folder** ustvarita mapo `static`, v njej pa `trgovina`.
Če katera mapa že obstaja, jo uporabita. V `trgovina` z **New File** ustvarita:

```text
backend/
  apps/
    catalog/
      static/
        trgovina/
          index.html
          style.css
          app.js
```

Imena prepišita natančno. Datoteka naj bo `index.html`, ne `index.html.txt`.
Če datoteke že vsebujejo vajino delo, jih ne prepišita; primer najprej primerjajta z Benom.

Ta lokacija omogoča, da HTML, CSS in JavaScript za lokalno delo postreže že
obstoječi Django strežnik. Nastavitev v Pythonu za ta primer ni treba spreminjati.

## 4. Vstavita začetno vsebino

V vsako datoteko kopirajta samo vsebino ustreznega okvirčka in jo shranita s **Ctrl + S**.

### `index.html` — vsebina strani

```html
<!doctype html>
<html lang="sl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Naša športna trgovina</title>
  <link rel="stylesheet" href="./style.css">
  <script src="./app.js" defer></script>
</head>
<body>
  <header>
    <h1>Naša športna trgovina</h1>
    <p>Oprema za vsak športni dan.</p>
  </header>
  <main>
    <h2>Izdelki</h2>
    <p id="sporocilo" role="status">Nalagam izdelke …</p>
    <section id="izdelki" aria-label="Seznam izdelkov"></section>
  </main>
</body>
</html>
```

### `style.css` — videz strani

```css
body {
  font-family: Arial, sans-serif;
  margin: 0;
  background: #f3f5f7;
  color: #17212b;
}
header { background: #164e63; color: white; padding: 24px; }
main { max-width: 1000px; margin: auto; padding: 24px; }
#izdelki {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 16px;
}
.izdelek { background: white; padding: 20px; border-radius: 12px; }
.cena { font-weight: bold; color: #164e63; }
```

### `app.js` — pridobivanje izdelkov

```javascript
const seznam = document.querySelector('#izdelki');
const sporocilo = document.querySelector('#sporocilo');

async function prikaziIzdelke() {
  try {
    // Backend vprašamo za izdelke. GET pomeni: preberi podatke.
    const odgovor = await fetch('/api/products/');
    if (!odgovor.ok) {
      throw new Error(`Backend je vrnil napako ${odgovor.status}.`);
    }
    const izdelki = await odgovor.json();
    seznam.replaceChildren();

    for (const izdelek of izdelki) {
      const kartica = document.createElement('article');
      kartica.className = 'izdelek';

      const naslov = document.createElement('h3');
      naslov.textContent = izdelek.name;

      const opis = document.createElement('p');
      opis.textContent = izdelek.description;

      const cena = document.createElement('p');
      cena.className = 'cena';
      cena.textContent = new Intl.NumberFormat('sl-SI', {
        style: 'currency', currency: 'EUR',
      }).format(Number(izdelek.price));

      kartica.append(naslov, opis, cena);
      seznam.append(kartica);
    }

    sporocilo.textContent = izdelki.length ? '' : 'Trenutno še ni izdelkov.';
  } catch (napaka) {
    sporocilo.textContent = 'Izdelkov ni mogoče naložiti. Preverita, ali backend deluje.';
    console.error(napaka);
  }
}

prikaziIzdelke();
```

Besed `name`, `description` in `price` v JavaScriptu ne prevajajta: tako se imenujejo
podatki, ki jih pošlje backend. Besedila za kupca, na primer naslov trgovine, pa lahko spreminjata.

## 5. Odprita svojo prvo stran

1. Ko so vse tri datoteke shranjene, v brskalniku odprita:
   **[http://localhost:8000/static/trgovina/index.html](http://localhost:8000/static/trgovina/index.html)**.
2. Videti morata temno moder naslovni del in kartice z izdelki, opisi ter cenami.
3. V HTML spremenita naslov, shranita in v brskalniku pritisnita **F5**.
4. V CSS spremenita barvo `#164e63`, shranita in osvežita stran.
5. Zožita okno brskalnika in preverita, kako se kartice razporedijo.

**Za ta način dela uporabljajta zgornji naslov na vratih 8000.** Datoteke ne odpirajta
z dvoklikom ali prek razširitve Live Server na vratih 5500. Stran in backend naj bosta
na istem naslovu, da bodo pozneje pravilno delovali tudi prijava, piškotki in košarica.
Če strežnik novih datotek ne najde, ga po ustvarjanju map ustavita in ponovno zaženita.

## Kaj naredita po prvem uspešnem prikazu?

Vsako stvar dodajta posebej in jo takoj preizkusita:

| Vrstni red | Naslednja naloga | Kdaj je končana? |
| --- | --- | --- |
| 1 | Uredita barve, razmike in postavitev. | Stran je berljiva tudi v ozkem oknu. |
| 2 | Dodajta slike izdelkov. | Slika se pokaže, če ima izdelek izpolnjeno polje `image`. |
| 3 | Dodajta iskanje in kategorije. | Prikažejo se samo iskani izdelki oziroma izbrana kategorija. |
| 4 | Dodajta registracijo in prijavo. | Kupec se prijavi s svojim računom. |
| 5 | Dodajta košarico. | Prijavljeni kupec doda izdelek, spremeni količino in ga odstrani. |
| 6 | Dodajta izbiro EN / ES / SLO. | Izbira ostane shranjena tudi po osvežitvi strani. |
| 7 | Dodajta oddajo in pregled naročil. | Kupec odda naročilo in ga vidi v svojem seznamu. |

Za razdelitev dela lahko **Marko najprej pripravi HTML in CSS**, **Liza pa prikaz
izdelkov in JavaScript**. Vlogi lahko zamenjata. Pred urejanjem iste datoteke se
dogovorita, kdo jo spreminja; spremembe naj pred združitvijo pregleda Beno.

### Naslovi, ki jih bosta najprej potrebovala

| Kaj želita prebrati? | Naslov za `fetch(...)` |
| --- | --- |
| Vsi aktivni izdelki | `/api/products/` |
| Kategorije | `/api/categories/` |
| Izdelki kategorije | `/api/products/?category=ID_KATEGORIJE` |
| Iskanje | `/api/products/?search=ISKANO_BESEDILO` |
| Trenutni jezik | `/api/auth/language/` |

`ID_KATEGORIJE` zamenjajta z dejanskim številom iz odgovora kategorij.
Pri iskanju uporabita `encodeURIComponent(iskanoBesedilo)`, da pravilno pošljeta
presledke in šumnike. Naslovi imajo po imenu poti zaključno poševnico `/`.

**Pri prijavi in košarici bo potreben še korak:** pred pošiljanjem sprememb frontend
pridobi zaščitni žeton CSRF z `/api/auth/csrf/` in ga pošlje v glavi `X-CSRFToken`.
To najprej povežita skupaj z Benom. Košarica zahteva prijavljenega uporabnika.
Gesel ne shranjujta v HTML, JavaScript ali localStorage.

Za menjavo jezika je že pripravljen
[celoten primer HTML in JavaScript v poročilu](backend/IMPLEMENTATION_REPORT.md#simple-frontend-example-for-the-team).
Za slovenščino API uporablja **`sl`**, čeprav na gumbu piše SLO. Backend vrne prevode
izdelkov, če so vneseni; prevode vajinih gumbov in menijev dodata v JavaScriptu.

Ko bosta potrebovala več, odprita [seznam vseh API-jev](http://localhost:8000/api/docs/)
ob zagnanem backendu. Datoteka `backend/openapi.yaml` opisuje podatke, ki jih API
pričakuje in vrača; za prve korake je ni treba urejati.

## Če kaj ne deluje

| Kaj vidita? | Kaj preverita? |
| --- | --- |
| Brskalnik se ne more povezati. | Ali terminal še teče in ali je zagnan `runserver`? |
| Napaka 404 pri strani. | Ali datoteka res leži v `backend/apps/catalog/static/trgovina/index.html`? Ponovno zaženita strežnik. |
| Stran nima barv. | Ali je datoteka poimenovana `style.css` in shranjena v isti mapi kot HTML? |
| Ostane »Nalagam izdelke …«. | Ali je `app.js` shranjen? Pritisnita F12, odprita Console in poglejta rdečo napako. |
| Spremembe niso vidne. | Shranita s Ctrl + S in osvežita s Ctrl + F5. |
| Vidita »Trenutno še ni izdelkov«. | Backend nima aktivnih izdelkov; Beno naj preveri admin. |
| Napaka 403 pri prijavi ali košarici. | Preverita CSRF, prijavo in isti naslov `localhost:8000`; pomagajta si z Benom. |
| Ukaz za Python ne deluje. | Preverita izbrani terminal, mapo in pripravo `.venv` skupaj z Benom. |

Benu pošljita **naslov strani, kaj sta kliknila in točno besedilo napake**.
Za prve korake urejata svoje tri datoteke. Podatke v bazi in nastavitve backenda
naj ureja Beno, da se lahko vidva osredotočita na stran.

### Dodatna razlaga za pripravo okolja

Ta vodič uporablja obstoječi Django `runserver` z razvojnimi nastavitvami (`DEBUG=True`).
Django takrat sam najde datoteke v mapi `static` znotraj aplikacije.
To je lokalni način dela, ne navodilo za objavo strani.
[Uradna razlaga streženja datotek](https://docs.djangoproject.com/en/6.0/howto/static-files/).
Meni za odpiranje terminala je opisan v
[navodilih za terminal v VS Code](https://code.visualstudio.com/docs/terminal/basics).
