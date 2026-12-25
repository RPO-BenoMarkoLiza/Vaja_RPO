// ESPORT - KOŠARICA
// Podatki: GET /api/cart/, PATCH in DELETE /api/cart/items/<id>/
// Vse cene in vsote izračuna backend, tukaj jih samo prikažemo.

const stanjeKosarice = document.getElementById("kosarica-stanje");
const povezavaPonudbe = document.getElementById("kosarica-ponudba");
const sporociloKosarice = document.getElementById("kosarica-sporocilo");
const vsebinaKosarice = document.getElementById("kosarica-vsebina");
const vrsticeKosarice = document.getElementById("kosarica-vrstice");
const skupajKosarice = document.getElementById("kosarica-skupaj");
const povezavaBlagajne = document.getElementById("kosarica-blagajna");

// Prazna vrstica košarice; vsebino vpiše osveziVrstico
function novaVrstica(id) {
    const element = document.createElement("li");
    element.id = "vrstica-" + id;
    element.className = "esport-kosarica-vrstica";

    const slika = document.createElement("img");
    slika.alt = "";
    slika.className = "esport-kosarica-slika";

    const opis = document.createElement("div");
    const ime = document.createElement("a");
    ime.className = "esport-kosarica-ime";
    const cena = document.createElement("p");
    cena.className = "esport-kosarica-cena";
    const zaloga = document.createElement("p");
    zaloga.className = "esport-sporocilo";
    opis.append(ime, cena, zaloga);

    const kolicina = document.createElement("div");
    const oznaka = document.createElement("label");
    oznaka.htmlFor = "kolicina-" + id;
    const polje = document.createElement("input");
    polje.id = "kolicina-" + id;
    polje.className = "marko-izbira esport-kolicina";
    polje.type = "number";
    polje.min = "1";
    polje.addEventListener("change", () => {
        spremeniVrstico(id, { metoda: "PATCH", podatki: { quantity: polje.value } });
    });
    kolicina.append(oznaka, polje);

    const znesek = document.createElement("p");
    znesek.className = "marko-cena esport-kosarica-znesek";

    const odstrani = document.createElement("button");
    odstrani.type = "button";
    odstrani.className = "esport-filter";
    odstrani.addEventListener("click", () => spremeniVrstico(id, { metoda: "DELETE" }));

    element.append(slika, opis, kolicina, znesek, odstrani);
    return element;
}

// Vpiše podatke in prevode v obstoječo vrstico
function osveziVrstico(element, vrstica) {
    const izdelek = vrstica.product;
    element.querySelector("img").src = slikaIzdelka(izdelek);

    const ime = element.querySelector(".esport-kosarica-ime");
    ime.href = "izdelek.html?id=" + izdelek.id;
    ime.textContent = izdelek.name;
    element.querySelector(".esport-kosarica-cena").textContent =
        prevod("cena_na_kos") + ": " + oblikujCeno(izdelek.price);
    const zaloga = element.querySelector(".esport-sporocilo");
    zaloga.hidden = vrstica.is_available;
    zaloga.textContent = prevod("razprodano");

    element.querySelector("label").textContent = prevod("kolicina");
    element.querySelector("input").value = vrstica.quantity;
    element.querySelector(".esport-kosarica-znesek").textContent = oblikujCeno(vrstica.line_total);

    const odstrani = element.querySelector("button");
    odstrani.textContent = prevod("odstrani");
    odstrani.setAttribute("aria-label", prevod("odstrani") + ": " + izdelek.name);
}

function prikaziKosarico(kosarica) {
    const prazna = kosarica.items.length === 0;
    stanjeKosarice.hidden = !prazna;
    stanjeKosarice.textContent = prevod("prazna_kosarica");
    povezavaPonudbe.hidden = !prazna;
    vsebinaKosarice.hidden = prazna;

    // Obstoječe vrstice ohranimo: če bi gumb med klikom zamenjali, bi se klik izgubil
    const idVrstic = kosarica.items.map(vrstica => "vrstica-" + vrstica.id);
    [...vrsticeKosarice.children].forEach(element => {
        if (!idVrstic.includes(element.id)) {
            element.remove();
        }
    });
    kosarica.items.forEach(vrstica => {
        let element = document.getElementById("vrstica-" + vrstica.id);
        if (!element) {
            element = novaVrstica(vrstica.id);
            vrsticeKosarice.append(element);
        }
        osveziVrstico(element, vrstica);
    });

    skupajKosarice.textContent = oblikujCeno(kosarica.total);

    // Povezava brez naslova ni klikljiva
    if (kosarica.items.every(vrstica => vrstica.is_available)) {
        povezavaBlagajne.href = "blagajna.html";
        povezavaBlagajne.removeAttribute("aria-disabled");
    } else {
        povezavaBlagajne.removeAttribute("href");
        povezavaBlagajne.setAttribute("aria-disabled", "true");
    }

    posodobiKosarico(kosarica);
}

async function naloziKosarico() {
    try {
        prikaziKosarico(await apiZahteva("/cart/"));
    } catch (napaka) {
        if (napaka.status === 403) {
            naPrijavo();
            return;
        }
        vsebinaKosarice.hidden = true;
        stanjeKosarice.hidden = false;
        stanjeKosarice.textContent = prevod("kosarica_napaka") + " " + napaka.message;
    }
}

// Spremembe pošiljamo eno za drugo, da na strežniku ostane zadnja vnesena količina.
// Po zadnji košarico preberemo znova, tako da polja vedno kažejo shranjeno stanje.
let zadnjaSprememba = Promise.resolve();

function spremeniVrstico(idVrstice, zahteva) {
    const sprememba = zadnjaSprememba.then(async () => {
        sporociloKosarice.textContent = "";
        try {
            await apiZahteva("/cart/items/" + idVrstice + "/", zahteva);
        } catch (napaka) {
            sporociloKosarice.textContent = napaka.message;
        }
        if (sprememba === zadnjaSprememba) {
            await naloziKosarico();
        }
    });
    zadnjaSprememba = sprememba;
}

// Ob zamenjavi jezika naložimo prevedena imena
document.addEventListener("esport-jezik", function () {
    sporociloKosarice.textContent = "";
    naloziKosarico();
});

// Prvo nalaganje strani (ko je jezik nastavljen tudi na backendu)
jezikNalozen.then(naloziKosarico);
