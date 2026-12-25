// ESPORT - SEZNAM IZDELKOV
// Podatki: GET /api/categories/ in GET /api/products/
//
// Vse izdelke naložimo enkrat za vsak jezik. Iščemo in razvrščamo v brskalniku, ker SQLite
// velikih in malih črk zunaj ASCII ne izenači ("Žoga" ne bi našla "žoga").
// Izbrani filtri so v naslovu strani: ?kategorija=nogomet&iskanje=žoga&razvrsti=cena-gor&zaloga=1

const filtri = new URLSearchParams(window.location.search);

const razvrstitve = {
    "ime": (a, b) => a.name.localeCompare(b.name, document.documentElement.lang),
    "cena-gor": (a, b) => a.price - b.price,
    "cena-dol": (a, b) => b.price - a.price,
    "novo": (a, b) => b.id - a.id
};

const naslovSeznama = document.getElementById("izdelki-naslov");
const seznamKategorij = document.getElementById("izdelki-kategorije");
const seznamIzdelkov = document.getElementById("izdelki-seznam");
const stanjeSeznama = document.getElementById("izdelki-stanje");
const steviloIzdelkov = document.getElementById("izdelki-stevilo");
const praznoIskanje = document.getElementById("izdelki-prazno");
const izbiraRazvrstitve = document.getElementById("izdelki-razvrsti");
const samoNaZalogi = document.getElementById("izdelki-zaloga");
const poljeIskanja = document.getElementById("iskanje");

let kategorije = [];
let izdelki = [];
let kartice = new Map();

// Besedilo brez velikih črk in strešic, da "zoga" najde "Žoga"
function zaIskanje(besedilo) {
    return besedilo.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
}

function nastaviFilter(ime, vrednost) {
    if (vrednost) {
        filtri.set(ime, vrednost);
    } else {
        filtri.delete(ime);
    }
    const niz = filtri.toString();
    history.replaceState(null, "", window.location.pathname + (niz ? "?" + niz : ""));
    oznaciMeni();
    prikaziIzdelke();
}

function prikaziIzdelke() {
    const izbrana = filtri.get("kategorija") || "";
    const besede = zaIskanje(filtri.get("iskanje") || "").split(/\s+/);
    const razvrsti = razvrstitve[filtri.get("razvrsti")] || razvrstitve["ime"];

    const najdeni = izdelki
        .filter(izdelek => !izbrana || izdelek.category.slug === izbrana)
        .filter(izdelek => !filtri.has("zaloga") || izdelek.stock > 0)
        .filter(izdelek => {
            const besedilo = zaIskanje([izdelek.name, izdelek.description, izdelek.category.name].join(" "));
            return besede.every(beseda => besedilo.includes(beseda));
        })
        .sort(razvrsti);

    seznamIzdelkov.replaceChildren(...najdeni.map(izdelek => kartice.get(izdelek.id)));
    steviloIzdelkov.textContent = prevod("stevilo_izdelkov") + ": " + najdeni.length;
    praznoIskanje.hidden = najdeni.length > 0;

    const kategorija = kategorije.find(ena => ena.slug === izbrana);
    naslovSeznama.textContent = kategorija ? kategorija.name : prevod("vsi_izdelki");
    seznamKategorij.querySelectorAll("button").forEach(gumb => {
        gumb.setAttribute("aria-pressed", String(gumb.value === izbrana));
    });
}

function gumbKategorije(oznaka, ime, stevilo) {
    const gumb = document.createElement("button");
    gumb.type = "button";
    gumb.value = oznaka;
    gumb.append(ime);
    const napis = document.createElement("span");
    napis.textContent = stevilo;
    gumb.append(napis);
    gumb.addEventListener("click", () => nastaviFilter("kategorija", oznaka));

    const vrstica = document.createElement("li");
    vrstica.append(gumb);
    return vrstica;
}

async function naloziIzdelke() {
    try {
        [kategorije, izdelki] = await Promise.all([apiZahteva("/categories/"), apiZahteva("/products/")]);
    } catch (napaka) {
        stanjeSeznama.hidden = false;
        stanjeSeznama.textContent = prevod("podatki_napaka") + " " + napaka.message;
        return;
    }
    kartice = new Map(izdelki.map(izdelek => [izdelek.id, karticaIzdelka(izdelek)]));
    seznamKategorij.replaceChildren(
        gumbKategorije("", prevod("vsi_izdelki"), izdelki.length),
        ...kategorije.map(kategorija => gumbKategorije(kategorija.slug, kategorija.name,
            izdelki.filter(izdelek => izdelek.category.slug === kategorija.slug).length)));
    stanjeSeznama.hidden = true;
    prikaziIzdelke();
}

poljeIskanja.value = filtri.get("iskanje") || "";
izbiraRazvrstitve.value = filtri.get("razvrsti") in razvrstitve ? filtri.get("razvrsti") : "ime";
samoNaZalogi.checked = filtri.has("zaloga");

// Polje v glavi na tej strani filtrira že med tipkanjem, Enter pa ohrani kategorijo in razvrstitev
poljeIskanja.addEventListener("input", () => nastaviFilter("iskanje", poljeIskanja.value.trim()));
poljeIskanja.form.addEventListener("submit", dogodek => dogodek.preventDefault());
izbiraRazvrstitve.addEventListener("change", () => nastaviFilter("razvrsti", izbiraRazvrstitve.value));
samoNaZalogi.addEventListener("change", () => nastaviFilter("zaloga", samoNaZalogi.checked ? "1" : ""));

document.getElementById("izdelki-pocisti").addEventListener("click", function () {
    poljeIskanja.value = "";
    samoNaZalogi.checked = false;
    filtri.delete("kategorija");
    filtri.delete("zaloga");
    nastaviFilter("iskanje", "");
});

// Ob zamenjavi jezika naložimo prevedena imena
document.addEventListener("esport-jezik", naloziIzdelke);

// Prvo nalaganje strani (ko je jezik nastavljen tudi na backendu)
jezikNalozen.then(naloziIzdelke);
