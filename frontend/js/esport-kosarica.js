// ESPORT - KOŠARICA (stanje, gumb v glavi in spustna košarica)
// Podatki: GET /api/cart/, POST /api/cart/items/, PATCH in DELETE /api/cart/items/<id>/
//
// Samo ta skripta bere in spreminja košarico. Po vsakem branju sproži dogodek "esport-kosarica" s podatki
//   { kosarica, napaka, sporocilo }
// kjer je kosarica null, če branje ni uspelo (napaka.status 403 pomeni gosta), sporocilo pa napaka zadnje spremembe.
// Vse cene in vsote izračuna backend, tukaj jih samo prikažemo.

const gumbKosarice = document.getElementById("glava-kosarica");
const spustnaKosarica = document.getElementById("spustna-kosarica");
const sporociloSpustne = document.getElementById("spustna-sporocilo");

// Spremembe pošiljamo eno za drugo, da na strežniku ostane zadnja vnesena količina.
// Po zadnji košarico preberemo znova, tako da polja vedno kažejo shranjeno stanje.
// Brez zahteve košarico samo preberemo. Vrne napako ali null.
let zadnjaSprememba = Promise.resolve();

function osveziKosarico(pot = null, zahteva = null) {
    const sprememba = zadnjaSprememba.then(async () => {
        let napaka = null;
        if (zahteva) {
            try {
                await apiZahteva(pot, zahteva);
            } catch (napakaSpremembe) {
                // Vrstice, ki je ni več, ni treba odstraniti še enkrat (dvojni klik)
                if (zahteva.metoda !== "DELETE" || napakaSpremembe.status !== 404) {
                    napaka = napakaSpremembe;
                }
            }
        }
        if (sprememba !== zadnjaSprememba) {
            return napaka;
        }

        let kosarica = null;
        let napakaBranja = null;
        try {
            kosarica = await apiZahteva("/cart/");
        } catch (napakaZahteve) {
            napakaBranja = napakaZahteve;
        }
        // Če je uporabnik med branjem že spremenil količino, je ta odgovor zastarel
        if (sprememba === zadnjaSprememba) {
            document.dispatchEvent(new CustomEvent("esport-kosarica", {
                detail: { kosarica, napaka: napakaBranja, sporocilo: napaka ? napaka.message : "" }
            }));
        }
        return napaka;
    });
    zadnjaSprememba = sprememba;
    return sprememba;
}

// Doda izdelek in odpre spustno košarico. Napako izpiše v podani element (aria-live), brez njega pa v spustno košarico.
async function dodajVKosarico(idIzdelka, kolicina, gumb, sporocilo = null) {
    gumb.disabled = true;
    if (sporocilo) {
        sporocilo.textContent = "";
    }

    const napaka = await osveziKosarico("/cart/items/", {
        metoda: "POST",
        podatki: { product_id: idIzdelka, quantity: kolicina }
    });

    gumb.disabled = false;
    if (napaka && napaka.status === 403) {
        naPrijavo();
    } else if (napaka && sporocilo) {
        sporocilo.textContent = napaka.message;
    } else {
        prikaziSpustno(true);
        sporociloSpustne.classList.toggle("esport-uspeh", !napaka);
        sporociloSpustne.textContent = napaka ? napaka.message : prevod("dodano_v_kosarico");
    }
}

// Ob vnosno polje za količino postavi gumba "−" in "+"; tudi ob kliku nanju polje sproži dogodek change
function dodajGumbaKolicine(polje) {
    const okvir = document.createElement("div");
    okvir.className = "esport-kolicina";
    polje.before(okvir);

    const [manj, vec] = [["−", "zmanjsaj_kolicino", "stepDown"], ["+", "povecaj_kolicino", "stepUp"]].map(([znak, kljuc, korak]) => {
        const gumb = document.createElement("button");
        gumb.type = "button";
        const napis = document.createElement("span");
        napis.setAttribute("aria-hidden", "true");
        napis.textContent = znak;
        gumb.append(napis, skritNapis(kljuc));
        gumb.addEventListener("click", () => {
            polje[korak]();
            manj.disabled = polje.value <= 1;
            polje.dispatchEvent(new Event("change"));
        });
        return gumb;
    });

    manj.className = "esport-kolicina-manj";
    manj.disabled = true;
    polje.addEventListener("input", () => { manj.disabled = polje.value <= 1; });
    okvir.append(manj, polje, vec);
}

// Prazna vrstica košarice; vsebino vpiše osveziVrstico
function novaVrstica(id) {
    const element = document.createElement("li");
    element.dataset.vrstica = id;
    element.className = "esport-kosarica-vrstica";

    const slika = document.createElement("img");
    slika.alt = "";

    const opis = document.createElement("div");
    opis.className = "esport-kosarica-opis";
    const ime = document.createElement("a");
    const stanje = document.createElement("p");
    opis.append(ime, stanje);

    const kolicina = document.createElement("div");
    const polje = document.createElement("input");
    polje.type = "number";
    polje.min = "1";
    polje.addEventListener("change", () => {
        osveziKosarico("/cart/items/" + id + "/", { metoda: "PATCH", podatki: { quantity: polje.value } });
    });
    kolicina.append(polje);

    const znesek = document.createElement("p");
    znesek.className = "marko-cena";

    const odstrani = document.createElement("button");
    odstrani.type = "button";
    odstrani.className = "esport-gumb-povezava";
    odstrani.addEventListener("click", dogodek => {
        // Drugi klik dvojnega klika bi zadel naslednjo vrstico, ki se medtem premakne pod miško (tipkovnica ima detail 0)
        if (dogodek.detail <= 1) {
            osveziKosarico("/cart/items/" + id + "/", { metoda: "DELETE" });
        }
    });

    element.append(slika, opis, kolicina, znesek, odstrani);
    dodajGumbaKolicine(polje);
    return element;
}

// Vpiše podatke in prevode v obstoječo vrstico
function osveziVrstico(element, vrstica) {
    const izdelek = vrstica.product;
    element.querySelector("img").src = slikaIzdelka(izdelek);

    const ime = element.querySelector("a");
    ime.href = naslovStrani("pages/izdelek.html?id=" + izdelek.id);
    ime.textContent = izdelek.name;

    // Ena sama vrstica besedila: ko se zaloga spremeni, se gumbi pod miško ne premaknejo
    const stanje = element.querySelector(".esport-kosarica-opis p");
    stanje.classList.toggle("esport-napaka", !vrstica.is_available);
    stanje.textContent = vrstica.is_available
        ? prevod("cena_na_kos") + ": " + oblikujCeno(izdelek.price)
        : prevod("razprodano");

    const polje = element.querySelector("input");
    polje.value = vrstica.quantity;
    polje.setAttribute("aria-label", prevod("kolicina"));
    element.querySelector(".esport-kolicina-manj").disabled = vrstica.quantity <= 1;
    element.querySelector(".marko-cena").textContent = oblikujCeno(vrstica.line_total);

    const odstrani = element.querySelector(".esport-gumb-povezava");
    odstrani.textContent = prevod("odstrani");
    odstrani.setAttribute("aria-label", prevod("odstrani") + ": " + izdelek.name);
}

// Izpiše vrstice, vsoto in povezavo na blagajno; uporabljata jo spustna košarica in kosarica.html
function izpisiKosarico(kosarica, seznam, skupaj, povezavaBlagajne) {
    // Obstoječe vrstice ohranimo: če bi gumb med klikom zamenjali, bi se klik izgubil
    const stare = new Map([...seznam.children].map(element => [Number(element.dataset.vrstica), element]));
    kosarica.items.forEach(vrstica => {
        let element = stare.get(vrstica.id);
        stare.delete(vrstica.id);
        if (!element) {
            element = novaVrstica(vrstica.id);
            seznam.append(element);
        }
        osveziVrstico(element, vrstica);
    });
    stare.forEach(element => element.remove());

    skupaj.textContent = oblikujCeno(kosarica.total);

    // Povezava brez naslova ni klikljiva
    if (kosarica.items.every(vrstica => vrstica.is_available)) {
        povezavaBlagajne.href = naslovStrani("pages/blagajna.html");
        povezavaBlagajne.removeAttribute("aria-disabled");
    } else {
        povezavaBlagajne.removeAttribute("href");
        povezavaBlagajne.setAttribute("aria-disabled", "true");
    }
}

// Število kosov v glavi, npr. "Košarica (3)"
function izpisiZnacko(kosarica) {
    const steviloKosov = kosarica ? kosarica.items.reduce((vsota, vrstica) => vsota + vrstica.quantity, 0) : 0;
    const znacka = document.getElementById("glava-kosarica-znacka");
    znacka.hidden = steviloKosov === 0;
    znacka.textContent = steviloKosov;
    document.getElementById("glava-kosarica-stevilo").textContent = steviloKosov ? " (" + steviloKosov + ")" : "";
}

document.addEventListener("esport-kosarica", function ({ detail: { kosarica, napaka, sporocilo } }) {
    izpisiZnacko(kosarica);

    const gost = Boolean(napaka) && napaka.status === 403;
    const prazna = Boolean(kosarica) && kosarica.items.length === 0;
    const imaIzdelke = Boolean(kosarica) && !prazna;

    sporociloSpustne.classList.remove("esport-uspeh");
    sporociloSpustne.textContent = gost ? "" : sporocilo;
    document.getElementById("spustna-vsebina").hidden = !imaIzdelke;
    document.getElementById("spustna-prazna").hidden = imaIzdelke;
    document.getElementById("spustna-prijava").hidden = !gost;
    document.getElementById("spustna-ponudba").hidden = !prazna;

    if (imaIzdelke) {
        izpisiKosarico(kosarica, document.getElementById("spustna-vrstice"),
            document.getElementById("spustna-skupaj"), document.getElementById("spustna-blagajna"));
        return;
    }
    document.getElementById("spustna-stanje").textContent = prazna ? prevod("prazna_kosarica")
        : gost ? prevod("kosarica_gost")
        : prevod("kosarica_napaka") + " " + napaka.message;
});

// Na blagajni gumb vodi na stran košarice, da se povzetek ne spremeni med izpolnjevanjem obrazca
const naBlagajni = window.location.pathname.endsWith("/blagajna.html");
// Sporočilo velja le, dokler je košarica odprta; zaprti ga lahko vpiše tudi sprememba na strani izdelka ali košarice
const prikaziSpustno = naBlagajni ? null : spustniMeni(gumbKosarice, spustnaKosarica, () => {
    sporociloSpustne.textContent = "";
});

if (!naBlagajni) {
    gumbKosarice.setAttribute("aria-expanded", "false");
    gumbKosarice.setAttribute("aria-controls", "spustna-kosarica");
    document.getElementById("spustna-zapri").addEventListener("click", () => {
        prikaziSpustno(false);
        gumbKosarice.focus();
    });
}

// Ob zamenjavi jezika naložimo prevedena imena
document.addEventListener("esport-jezik", () => osveziKosarico());

// Prvo branje počaka, da na dogodek čakajo tudi skripte strani in da backend pozna izbrani jezik
document.addEventListener("DOMContentLoaded", () => jezikNalozen.then(() => osveziKosarico()));
