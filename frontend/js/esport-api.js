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

// Zvezdice za oceno (npr. 4.5 -> ★★★★☆)
function zvezdice(ocena) {
    const polne = Math.round(ocena || 0);
    return "★".repeat(polne) + "☆".repeat(5 - polne);
}

// Prijavljenemu uporabniku v meniju pokažemo "Moj profil" in "Odjava"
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
}

document.addEventListener("DOMContentLoaded", posodobiMeni);
