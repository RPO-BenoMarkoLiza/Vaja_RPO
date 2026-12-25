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

// Napaka z razumljivim sporočilom iz odgovora API-ja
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
        return "Prišlo je do napake. Poskusite znova.";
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

    if (metoda !== "GET") {
        glave["Content-Type"] = "application/json";
        glave["X-CSRFToken"] = await csrfZeton();
    }

    const odgovor = await fetch(ESPORT_API + pot, {
        method: metoda,
        headers: glave,
        credentials: "same-origin",
        body: podatki ? JSON.stringify(podatki) : null
    });

    const besedilo = await odgovor.text();
    const vsebina = besedilo ? JSON.parse(besedilo) : null;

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

// Vrstica z izdelkom na blagajni in na strani naročila: "Izdelek, 2 × 24,99 €" in znesek
function vrsticaPostavke(ime, kolicina, cena, znesek) {
    const element = document.createElement("li");
    const opis = document.createElement("span");
    opis.textContent = ime + ", " + kolicina + " × " + oblikujCeno(cena);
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

// Slika izdelka (brez svoje slike uporabimo sliko kategorije)
function slikaIzdelka(izdelek) {
    return izdelek.image || "../marko-slike/" + izdelek.category.slug + ".jpg";
}

// Neprijavljenega uporabnika pošljemo na prijavo, od tam pa nazaj na trenutno stran
function naPrijavo() {
    const stran = window.location.pathname.split("/").pop() + window.location.search;
    window.location.href = "prijava.html?naprej=" + encodeURIComponent(stran);
}

// V meni izpiše število kosov, npr. "Košarica (3)".
// Brez podane košarice jo prebere iz API-ja: GET /api/cart/
let zadnjaPosodobitev = 0;

async function posodobiKosarico(kosarica = null) {
    zadnjaPosodobitev += 1;
    const posodobitev = zadnjaPosodobitev;

    if (!kosarica) {
        kosarica = await apiZahteva("/cart/");
        // Med čakanjem je lahko prispelo novejše stanje
        if (posodobitev !== zadnjaPosodobitev) {
            return;
        }
    }

    const povezava = document.querySelector(".marko-menu a[href$='kosarica.html']");
    if (!povezava) {
        return;
    }

    let stevec = povezava.querySelector(".esport-kosarica-stevec");
    if (!stevec) {
        // prevediElemente zamenja celo besedilo elementa, zato ima števec svoj element
        const napis = document.createElement("span");
        napis.dataset.prevod = "kosarica";
        napis.textContent = povezava.textContent;
        stevec = document.createElement("span");
        stevec.className = "esport-kosarica-stevec";
        povezava.removeAttribute("data-prevod");
        povezava.replaceChildren(napis, stevec);
    }

    const steviloKosov = kosarica.items.reduce((vsota, vrstica) => vsota + vrstica.quantity, 0);
    stevec.textContent = steviloKosov ? " (" + steviloKosov + ")" : "";
}

// Doda izdelek v košarico in izid izpiše v podani element (aria-live)
async function dodajVKosarico(idIzdelka, kolicina, sporocilo) {
    sporocilo.textContent = "";
    try {
        const kosarica = await apiZahteva("/cart/items/", {
            metoda: "POST",
            podatki: { product_id: idIzdelka, quantity: kolicina }
        });
        posodobiKosarico(kosarica);
        sporocilo.textContent = prevod("dodano_v_kosarico");
    } catch (napaka) {
        if (napaka.status === 403) {
            naPrijavo();
            return;
        }
        sporocilo.textContent = napaka.message;
    }
}

// Prijavljenemu uporabniku v meniju pokažemo "Moj profil", "Moja naročila", "Odjava" in število kosov v košarici
async function posodobiMeni() {
    const prijava = document.querySelector("[data-seja='prijava']");
    const registracija = document.querySelector("[data-seja='registracija']");
    if (!prijava || !registracija) {
        return;
    }

    const uporabnik = await trenutniUporabnik();
    if (!uporabnik) {
        return;
    }

    const narocila = document.createElement("a");
    narocila.href = prijava.href.replace("prijava.html", "stara-narocila.html");
    narocila.dataset.prevod = "moja_narocila";
    narocila.textContent = "Moja naročila";
    prijava.after(narocila);

    prijava.href = prijava.href.replace("prijava.html", "profil.html");
    prijava.dataset.prevod = "profil";
    prijava.textContent = "Moj profil";

    registracija.href = "#";
    registracija.dataset.prevod = "odjava";
    registracija.textContent = "Odjava";
    registracija.addEventListener("click", async function (dogodek) {
        dogodek.preventDefault();
        await apiZahteva("/auth/logout/", { metoda: "POST" });
        window.location.reload();
    });

    // Prevodi so bili lahko naloženi že pred odgovorom API-ja
    prevediElemente(prijava.parentElement);

    await posodobiKosarico();
}

document.addEventListener("DOMContentLoaded", posodobiMeni);

// Po gumbu "Nazaj" lahko brskalnik pokaže shranjeno stran s starimi podatki, zato jo naložimo znova
window.addEventListener("pageshow", function (dogodek) {
    if (dogodek.persisted) {
        window.location.reload();
    }
});
