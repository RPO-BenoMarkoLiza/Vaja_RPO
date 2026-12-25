// ESPORT - STRAN KOŠARICE
// Stanje košarice in vse spremembe so v esport-kosarica.js, stran samo prikaže podatke iz dogodka.

const stanjeKosarice = document.getElementById("kosarica-stanje");
const povezavaPonudbe = document.getElementById("kosarica-ponudba");
const vsebinaKosarice = document.getElementById("kosarica-vsebina");

document.addEventListener("esport-kosarica", function ({ detail: { kosarica, napaka, sporocilo } }) {
    if (napaka && napaka.status === 403) {
        naPrijavo();
        return;
    }

    const imaIzdelke = Boolean(kosarica) && kosarica.items.length > 0;
    document.getElementById("kosarica-sporocilo").textContent = sporocilo;
    vsebinaKosarice.hidden = !imaIzdelke;
    stanjeKosarice.hidden = imaIzdelke;
    povezavaPonudbe.hidden = !kosarica || imaIzdelke;

    if (imaIzdelke) {
        izpisiKosarico(kosarica, document.getElementById("kosarica-vrstice"),
            document.getElementById("kosarica-skupaj"), document.getElementById("kosarica-blagajna"));
    } else {
        stanjeKosarice.textContent = kosarica
            ? prevod("prazna_kosarica")
            : prevod("kosarica_napaka") + " " + napaka.message;
    }
});
