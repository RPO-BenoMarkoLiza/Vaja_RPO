// MARKO - PODROBNOSTI IZDELKOV
// Podatki se berejo iz backenda: GET /api/products/<id>/, /api/products/<id>/reviews/
// in /api/products/?category_slug=<kategorija>

// Pridobivanje ID-ja izdelka iz spletnega naslova
const parametri = new URLSearchParams(window.location.search);
const idIzdelka = Number(parametri.get("id"));

const stanjeIzdelka = document.querySelector("#izdelek-stanje");
const vsebinaIzdelka = document.querySelector("#izdelek-vsebina");
const obrazecNakupa = document.querySelector("#izdelek-nakup");
const kolicinaNakupa = document.querySelector("#izdelek-kolicina");
const gumbDodaj = document.querySelector("#izdelek-dodaj");
const sporociloNakupa = document.querySelector("#izdelek-sporocilo");
const obrazecMnenja = document.querySelector("#mnenje-obrazec");
const gumbMnenja = document.querySelector("#mnenje-oddaj");
const sporociloMnenja = document.querySelector("#mnenje-sporocilo");

dodajGumbaKolicine(kolicinaNakupa);

function prikaziIzdelek(izdelek) {
    document.title = izdelek.name + " | ESport";
    document.querySelector("#izdelek-ime").textContent = izdelek.name;
    document.querySelector("#izdelek-pot").textContent = izdelek.name;
    document.querySelector("#izdelek-opis").textContent = izdelek.description;
    document.querySelector("#izdelek-cena").textContent = oblikujCeno(izdelek.price);

    const kategorija = document.querySelector("#izdelek-kategorija");
    kategorija.textContent = izdelek.category.name;
    kategorija.href = "izdelki.html?kategorija=" + encodeURIComponent(izdelek.category.slug);

    const slika = document.querySelector("#izdelek-slika");
    slika.src = slikaIzdelka(izdelek);
    slika.alt = izdelek.name;

    const zaloga = document.querySelector("#izdelek-zaloga");
    zaloga.className = izdelek.stock > 0 ? "esport-uspeh" : "esport-napaka";
    zaloga.textContent = izdelek.stock > 0
        ? prevod(izdelek.stock <= 5 ? "zadnji_kosi" : "je_na_zalogi") + " (" + izdelek.stock + ")"
        : prevod("razprodano");
    gumbDodaj.disabled = izdelek.stock === 0;

    const ocena = document.querySelector("#izdelek-ocena");
    ocena.hidden = !izdelek.review_count;
    if (izdelek.review_count) {
        ocena.replaceChildren(elementOcene(izdelek.rating_average),
            " " + izdelek.rating_average + " / 5 (" + izdelek.review_count + ")");
    }
}

function vrsticaMnenja(mnenje) {
    const vrstica = document.createElement("li");
    const glava = document.createElement("p");
    const avtor = document.createElement("strong");
    avtor.textContent = mnenje.author;
    const datum = document.createElement("span");
    datum.textContent = oblikujDatum(mnenje.created_at);
    glava.append(elementOcene(mnenje.rating), avtor, datum);
    const besedilo = document.createElement("p");
    besedilo.textContent = mnenje.comment;
    vrstica.append(glava, besedilo);
    return vrstica;
}

async function naloziMnenja() {
    const mnenja = await apiZahteva("/products/" + idIzdelka + "/reviews/");
    document.querySelector("#izdelek-ni-mnenj").hidden = mnenja.length > 0;
    document.querySelector("#izdelek-mnenja").replaceChildren(...mnenja.map(vrsticaMnenja));
}

// Do štirje drugi izdelki iste kategorije
async function naloziSorodne(kategorija) {
    const izdelki = await apiZahteva("/products/?category_slug=" + encodeURIComponent(kategorija));
    const drugi = izdelki.filter(izdelek => izdelek.id !== idIzdelka).slice(0, 4);
    document.querySelector("#izdelek-sorodni").hidden = drugi.length === 0;
    document.querySelector("#izdelek-sorodni .marko-izdelki").replaceChildren(...drugi.map(karticaIzdelka));
}

async function naloziIzdelek() {
    sporociloNakupa.textContent = "";
    try {
        const izdelek = await apiZahteva("/products/" + idIzdelka + "/");
        prikaziIzdelek(izdelek);
        await Promise.all([naloziMnenja(), naloziSorodne(izdelek.category.slug)]);
        stanjeIzdelka.hidden = true;
        vsebinaIzdelka.hidden = false;
    } catch (napaka) {
        vsebinaIzdelka.hidden = true;
        stanjeIzdelka.hidden = false;
        stanjeIzdelka.textContent = napaka.status === 404
            ? prevod("izdelek_ni_najden")
            : prevod("podatki_napaka") + " " + napaka.message;
    }
}

obrazecNakupa.addEventListener("submit", function (dogodek) {
    dogodek.preventDefault();
    dodajVKosarico(idIzdelka, kolicinaNakupa.value, gumbDodaj, sporociloNakupa);
});

// API ne pove, ali je uporabnik izdelek že ocenil, zato obrazec vidi vsak prijavljen uporabnik
async function prikaziObrazecMnenja() {
    const uporabnik = await trenutniUporabnik();
    obrazecMnenja.hidden = !uporabnik;
    document.querySelector("#mnenje-gost").hidden = Boolean(uporabnik);
    document.querySelector("#mnenje-prijava").href = naslovPrijave();
}

obrazecMnenja.addEventListener("submit", async function (dogodek) {
    dogodek.preventDefault();
    gumbMnenja.disabled = true;
    sporociloMnenja.textContent = "";

    try {
        await apiZahteva("/products/" + idIzdelka + "/reviews/", {
            metoda: "POST",
            podatki: {
                rating: Number(new FormData(obrazecMnenja).get("ocena")),
                comment: document.querySelector("#mnenje-komentar").value
            }
        });
        obrazecMnenja.hidden = true;
        // Prebere novo povprečje, število ocen in seznam mnenj
        await naloziIzdelek();
        sporociloMnenja.classList.add("esport-uspeh");
        sporociloMnenja.dataset.prevod = "mnenje_objavljeno";
        sporociloMnenja.textContent = prevod("mnenje_objavljeno");
    } catch (napaka) {
        // Samo zavrnitev z "detail" pomeni, da je uporabnik izdelek že ocenil. Pri drugih napakah vnos ostane.
        obrazecMnenja.hidden = napaka.status === 400 && Boolean(napaka.podatki?.detail);
        sporociloMnenja.textContent = napaka.message;
    } finally {
        gumbMnenja.disabled = false;
    }
});

// Ob zamenjavi jezika naložimo prevedena imena
document.addEventListener("esport-jezik", function () {
    // Napaka ob obrazcu je v prejšnjem jeziku; sporočilo, ki je obrazec zamenjalo, ostane
    if (!obrazecMnenja.hidden) {
        sporociloMnenja.textContent = "";
    }
    naloziIzdelek();
});

// Prvo nalaganje strani (ko je jezik nastavljen tudi na backendu)
jezikNalozen.then(naloziIzdelek);
prikaziObrazecMnenja();
