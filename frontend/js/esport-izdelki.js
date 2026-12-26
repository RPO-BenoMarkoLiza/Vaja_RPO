// ESPORT - SEZNAM IZDELKOV IZ BACKENDA
// Podatki: GET /api/categories/ in GET /api/products/?category_slug=...&search=...

const parametriStrani = new URLSearchParams(window.location.search);
let izbranaKategorija = parametriStrani.get("kategorija") || "";
let iskalniNiz = "";

const seznamIzdelkov = document.getElementById("izdelki-seznam");
const stanjeSeznama = document.getElementById("izdelki-stanje");
const naslovSeznama = document.getElementById("izdelki-naslov");
const filtriKategorij = document.getElementById("izdelki-kategorije");
const poljeIskanja = document.getElementById("izdelki-iskanje");

// Obvestilo o dodajanju v košarico, vidno na dnu zaslona
const obvestilo = document.createElement("p");
obvestilo.className = "esport-obvestilo";
obvestilo.setAttribute("aria-live", "polite");
seznamIzdelkov.after(obvestilo);

let zamikObvestila;
async function dodajSKartice(idIzdelka) {
    await dodajVKosarico(idIzdelka, 1, obvestilo);
    clearTimeout(zamikObvestila);
    zamikObvestila = setTimeout(() => { obvestilo.textContent = ""; }, 5000);
}

// Gumbi za kategorije (prvi gumb prikaže vse izdelke)
async function naloziKategorije() {
    const kategorije = await apiZahteva("/categories/");
    filtriKategorij.innerHTML = "";

    const vse = [{ slug: "", name: null }].concat(kategorije);
    vse.forEach(kategorija => {
        const gumb = document.createElement("button");
        gumb.type = "button";
        gumb.className = "esport-filter";
        if (kategorija.name) {
            gumb.textContent = kategorija.name;
        } else {
            gumb.dataset.prevod = "vsi_izdelki";
            gumb.textContent = "Vsi izdelki";
        }
        gumb.setAttribute("aria-pressed", String(kategorija.slug === izbranaKategorija));
        gumb.addEventListener("click", function () {
            izbranaKategorija = kategorija.slug;
            history.replaceState(null, "", kategorija.slug ? "?kategorija=" + kategorija.slug : "izdelki.html");
            naloziKategorije();
            naloziIzdelke();
        });
        filtriKategorij.appendChild(gumb);

        if (kategorija.slug && kategorija.slug === izbranaKategorija) {
            naslovSeznama.removeAttribute("data-prevod");
            naslovSeznama.textContent = kategorija.name;
        }
    });

    if (!izbranaKategorija) {
        naslovSeznama.dataset.prevod = "vsi_izdelki";
    }

    if (typeof prevediElemente === "function") {
        prevediElemente(document);
    }
}

// Kartica posameznega izdelka
function karticaIzdelka(izdelek) {
    const kartica = document.createElement("article");
    kartica.className = "marko-izdelek";

    const slika = document.createElement("img");
    slika.src = slikaIzdelka(izdelek);
    slika.alt = izdelek.name;
    slika.className = "esport-izdelek-slika";

    const ime = document.createElement("h3");
    ime.textContent = izdelek.name;

    const ocena = document.createElement("p");
    ocena.className = "esport-ocena";
    ocena.textContent = izdelek.review_count
        ? zvezdice(izdelek.rating_average) + " (" + izdelek.review_count + ")"
        : "";

    const cena = document.createElement("p");
    cena.className = "marko-cena";
    cena.textContent = oblikujCeno(izdelek.price);

    const povezava = document.createElement("a");
    povezava.className = "marko-gumb";
    povezava.href = "izdelek.html?id=" + izdelek.id;
    povezava.dataset.prevod = "podrobnosti";
    povezava.textContent = "Podrobnosti";

    const dodaj = document.createElement("button");
    dodaj.type = "button";
    dodaj.className = "marko-gumb";
    dodaj.disabled = izdelek.stock === 0;
    dodaj.dataset.prevod = izdelek.stock > 0 ? "dodaj_v_kosarico" : "razprodano";
    dodaj.addEventListener("click", () => dodajSKartice(izdelek.id));

    const gumbi = document.createElement("div");
    gumbi.className = "esport-gumbi";
    gumbi.append(povezava, dodaj);

    kartica.append(slika, ime, ocena, cena, gumbi);
    return kartica;
}

async function naloziIzdelke() {
    const parametri = new URLSearchParams();
    if (izbranaKategorija) {
        parametri.set("category_slug", izbranaKategorija);
    }
    if (iskalniNiz) {
        parametri.set("search", iskalniNiz);
    }

    try {
        const izdelki = await apiZahteva("/products/?" + parametri.toString());
        seznamIzdelkov.innerHTML = "";
        izdelki.forEach(izdelek => seznamIzdelkov.appendChild(karticaIzdelka(izdelek)));

        stanjeSeznama.hidden = izdelki.length > 0;
        stanjeSeznama.dataset.prevod = "ni_izdelkov";
        stanjeSeznama.textContent = "Ni izdelkov, ki bi ustrezali iskanju.";

        if (typeof prevediElemente === "function") {
            prevediElemente(document);
        }
    } catch (napaka) {
        stanjeSeznama.hidden = false;
        stanjeSeznama.textContent = "Izdelkov ni bilo mogoče naložiti: " + napaka.message;
    }
}

// Iskanje med tipkanjem (z majhnim zamikom)
let zamikIskanja;
poljeIskanja.addEventListener("input", function () {
    clearTimeout(zamikIskanja);
    zamikIskanja = setTimeout(() => {
        iskalniNiz = poljeIskanja.value.trim();
        naloziIzdelke();
    }, 300);
});

// Ob zamenjavi jezika naložimo prevedena imena
document.addEventListener("esport-jezik", function () {
    naloziKategorije();
    naloziIzdelke();
});

// Prvo nalaganje strani (ko je jezik nastavljen tudi na backendu)
(typeof jezikNalozen !== "undefined" ? jezikNalozen : Promise.resolve()).then(() => {
    naloziKategorije();
    naloziIzdelke();
});
