// ESPORT - POVEZAVA Z BACKENDOM (Django REST API)
//
// Frontend in API tečeta na istem naslovu (http://localhost:8000), zato
// brskalnik sam pošilja sejni piškotek. Za POST/PATCH/DELETE Django zahteva
// CSRF žeton v glavi X-CSRFToken.

const ESPORT_API = "/api";

// Prebere vrednost piškotka (npr. csrftoken)
function preberiPiskotek(ime) {
    const vrstica = document.cookie
        .split("; ")
        .find(del => del.startsWith(ime + "="));
    return vrstica ? decodeURIComponent(vrstica.split("=")[1]) : null;
}

// Poskrbi, da imamo CSRF žeton (ob prvem obisku ga pridobimo s strežnika)
async function csrfZeton() {
    let zeton = preberiPiskotek("csrftoken");
    if (!zeton) {
        const odgovor = await fetch(ESPORT_API + "/auth/csrf/", { credentials: "same-origin" });
        zeton = (await odgovor.json()).csrfToken;
    }
    return zeton;
}

// Napaka z razumljivim sporočilom iz odgovora API-ja; status 0 pomeni, da strežnik ni odgovoril
class ApiNapaka extends Error {
    constructor(status, podatki) {
        super(sporociloNapake(podatki));
        this.status = status;
        this.podatki = podatki;
    }
}

// Django REST Framework vrača napake kot {"polje": ["sporočilo"]} ali {"detail": "..."}
function sporociloNapake(podatki) {
    if (!podatki) {
        return prevod("napaka_splosna");
    }
    if (typeof podatki === "string") {
        return podatki;
    }
    if (podatki.detail) {
        return podatki.detail;
    }
    return Object.values(podatki).flat().join(" ");
}

// Glavna funkcija za klic API-ja
async function apiZahteva(pot, { metoda = "GET", podatki = null } = {}) {
    const glave = { "Accept": "application/json" };
    let odgovor;
    let besedilo;

    try {
        if (metoda !== "GET") {
            glave["Content-Type"] = "application/json";
            glave["X-CSRFToken"] = await csrfZeton();
        }

        odgovor = await fetch(ESPORT_API + pot, {
            method: metoda,
            headers: glave,
            credentials: "same-origin",
            body: podatki ? JSON.stringify(podatki) : null
        });
        besedilo = await odgovor.text();
    } catch (napaka) {
        // Prekinjena povezava: brskalnikovo sporočilo "Failed to fetch" ni prevedeno
        throw new ApiNapaka(0, null);
    }

    let vsebina = null;
    try {
        vsebina = besedilo ? JSON.parse(besedilo) : null;
    } catch (napaka) {
        // Ob napaki strežnika je odgovor lahko stran HTML namesto podatkov
        throw new ApiNapaka(odgovor.status, null);
    }

    if (!odgovor.ok) {
        throw new ApiNapaka(odgovor.status, vsebina);
    }
    return vsebina;
}

// Trenutno prijavljen uporabnik ali null
async function trenutniUporabnik() {
    try {
        return await apiZahteva("/auth/me/");
    } catch (napaka) {
        return null;
    }
}

// Cena v obliki 24,99 €
function oblikujCeno(cena) {
    return Number(cena).toLocaleString("sl-SI", { style: "currency", currency: "EUR" });
}

// Datum in ura v izbranem jeziku, npr. 25. dec. 2026, 10:30
function oblikujDatum(datum) {
    return new Date(datum).toLocaleString(document.documentElement.lang, { dateStyle: "medium", timeStyle: "short" });
}

// Stanje plačila naročila; neplačano ima različen pomen glede na način plačila in preklic
function stanjePlacila(narocilo) {
    if (narocilo.payment_status === "paid") {
        return prevod("placano");
    }
    if (narocilo.payment_status === "refunded") {
        return prevod("placilo_refunded");
    }
    if (narocilo.status === "cancelled") {
        return prevod("ni_placano");
    }
    return prevod(narocilo.payment_method === "card" ? "caka_na_placilo" : "placilo_ob_dostavi");
}

// Vrstica z izdelkom na blagajni in na strani naročila: ime, pod njim "2 × 24,99 €" in desno znesek
function vrsticaPostavke(ime, kolicina, cena, znesek) {
    const element = document.createElement("li");
    const opis = document.createElement("span");
    const podrobnosti = document.createElement("small");
    podrobnosti.textContent = kolicina + " × " + oblikujCeno(cena);
    opis.append(ime, podrobnosti);
    const vsota = document.createElement("span");
    vsota.className = "marko-cena";
    vsota.textContent = oblikujCeno(znesek);
    element.append(opis, vsota);
    return element;
}

// Zvezdice za oceno (npr. 4.5 -> ★★★★☆)
function zvezdice(ocena) {
    const polne = Math.round(ocena || 0);
    return "★".repeat(polne) + "☆".repeat(5 - polne);
}

// Ocena z zvezdicami; bralnik zaslona prebere številko
function elementOcene(ocena) {
    const element = document.createElement("span");
    element.className = "esport-zvezdice";
    element.setAttribute("role", "img");
    element.setAttribute("aria-label", ocena + " / 5");
    element.textContent = zvezdice(ocena);
    return element;
}

// Slika izdelka (brez svoje slike uporabimo sliko kategorije)
function slikaIzdelka(izdelek) {
    return izdelek.image || naslovStrani("marko-slike/" + izdelek.category.slug + ".jpg");
}

// Kartica izdelka na seznamu, začetni strani in med sorodnimi izdelki
function karticaIzdelka(izdelek) {
    const kartica = document.createElement("article");
    kartica.className = "marko-izdelek";

    const slika = document.createElement("img");
    slika.src = slikaIzdelka(izdelek);
    slika.alt = "";
    slika.width = 400;
    slika.height = 300;
    slika.loading = "lazy";

    const ime = document.createElement("h3");
    ime.textContent = izdelek.name;

    const povezava = document.createElement("a");
    povezava.className = "marko-izdelek-povezava";
    povezava.href = naslovStrani("pages/izdelek.html?id=" + izdelek.id);
    povezava.append(slika, ime);

    const podatki = document.createElement("p");
    podatki.className = "marko-izdelek-podatki";
    podatki.textContent = izdelek.category.name;
    if (izdelek.review_count) {
        const ocena = document.createElement("span");
        ocena.append(elementOcene(izdelek.rating_average), " (" + izdelek.review_count + ")");
        podatki.append(ocena);
    }

    const cena = document.createElement("p");
    cena.className = "marko-cena";
    cena.textContent = oblikujCeno(izdelek.price);

    const dodaj = document.createElement("button");
    dodaj.type = "button";
    dodaj.className = "marko-gumb esport-gumb-nakup esport-gumb-ikona";
    dodaj.disabled = izdelek.stock === 0;
    dodaj.innerHTML = ikona("dodaj");
    dodaj.append(skritNapis(izdelek.stock > 0 ? "dodaj_v_kosarico" : "razprodano"));
    dodaj.addEventListener("click", () => dodajVKosarico(izdelek.id, 1, dodaj));

    const nakup = document.createElement("div");
    nakup.className = "marko-izdelek-nakup";
    nakup.append(cena, dodaj);

    kartica.append(povezava, podatki, nakup);

    if (izdelek.stock <= 5) {
        const oznaka = document.createElement("p");
        oznaka.className = "marko-izdelek-oznaka";
        oznaka.dataset.prevod = izdelek.stock > 0 ? "zadnji_kosi" : "razprodano";
        oznaka.textContent = prevod(oznaka.dataset.prevod);
        kartica.append(oznaka);
    }
    return kartica;
}

// Ime gumba z ikono: vidno bralnikom zaslona in prevedeno ob zamenjavi jezika
function skritNapis(kljuc) {
    const napis = document.createElement("span");
    napis.className = "skrito";
    napis.dataset.prevod = kljuc;
    napis.textContent = prevod(kljuc);
    return napis;
}

// Naslov prijave ali registracije, ki uporabnika nato vrne na trenutno stran.
// Z začetne strani se vrne nanjo tudi brez parametra naprej.
function naslovPrijave(cilj = "prijava.html") {
    const stran = window.location.pathname.split("/").pop();
    let naprej = null;
    if (["prijava.html", "registracija.html", "pozabljeno-geslo.html"].includes(stran)) {
        naprej = new URLSearchParams(window.location.search).get("naprej");
    } else if (window.location.pathname.includes("/pages/")) {
        naprej = stran + window.location.search;
    }
    const naslov = naslovStrani("pages/" + cilj);
    return naprej ? naslov + "?naprej=" + encodeURIComponent(naprej) : naslov;
}

function naPrijavo() {
    window.location.href = naslovPrijave();
}

// Po gumbu "Nazaj" lahko brskalnik pokaže shranjeno stran s starimi podatki, zato jo naložimo znova
window.addEventListener("pageshow", function (dogodek) {
    if (dogodek.persisted) {
        window.location.reload();
    }
});
