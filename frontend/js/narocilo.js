// ESPORT - STRAN NAROČILA
// Podatki: GET /api/orders/<id>/, plačilo: POST /api/orders/<id>/pay/, preklic: POST /api/orders/<id>/cancel/
// Plačilo je simulirano. Številke kartice in CVC ne shranjujemo in ne izpisujemo.

// Brez veljavne številke vprašamo za naročilo 0, na kar API odgovori s 404 (gostu pa s 403)
const idIzNaslova = new URLSearchParams(window.location.search).get("id");
const idNarocila = /^[0-9]+$/.test(idIzNaslova) ? idIzNaslova : "0";

const stanjeNarocila = document.getElementById("narocilo-stanje");
const vsebinaNarocila = document.getElementById("narocilo-vsebina");
const sporociloNarocila = document.getElementById("narocilo-sporocilo");
const gumbPreklica = document.getElementById("narocilo-preklici");
const obrazecPlacila = document.getElementById("placilo-obrazec");
const gumbPlacila = document.getElementById("placilo-gumb");
const placilaNarocila = document.getElementById("narocilo-placila");

let narocilo = null;

// Ena vrstica v seznamu plačil (uspešno, zavrnjeno ali vrnjeno)
function vrsticaPlacila(placilo) {
    const element = document.createElement("li");
    const opis = document.createElement("span");
    opis.textContent = prevod("placilo_" + placilo.status) + " (•••• " + placilo.card_last4 + "), "
        + oblikujDatum(placilo.created_at);
    const znesek = document.createElement("span");
    znesek.className = "marko-cena";
    znesek.textContent = oblikujCeno(placilo.amount);
    element.append(opis, znesek);
    return element;
}

function prikaziNarocilo() {
    stanjeNarocila.hidden = true;
    vsebinaNarocila.hidden = false;

    document.title = prevod("narocilo_st") + " " + narocilo.id + " | ESport";
    document.getElementById("narocilo-stevilka").textContent = narocilo.id;
    document.getElementById("narocilo-datum").textContent = oblikujDatum(narocilo.created_at);
    document.getElementById("narocilo-status").textContent = prevod("stanje_" + narocilo.status);
    document.getElementById("narocilo-placilo").textContent = stanjePlacila(narocilo);

    gumbPreklica.hidden = narocilo.status !== "placed";
    obrazecPlacila.hidden = !(narocilo.payment_method === "card"
        && narocilo.payment_status === "pending" && narocilo.status === "placed");

    document.getElementById("narocilo-vrstice").replaceChildren(...narocilo.items.map(vrstica =>
        vrsticaPostavke(vrstica.product_name, vrstica.quantity, vrstica.unit_price, vrstica.line_total)));
    document.getElementById("narocilo-skupaj").textContent = oblikujCeno(narocilo.total);

    const naslov = [narocilo.full_name, narocilo.address,
        narocilo.postal_code + " " + narocilo.city, narocilo.country];
    document.getElementById("narocilo-naslov").replaceChildren(...naslov.map(besedilo => {
        const vrstica = document.createElement("div");
        vrstica.textContent = besedilo;
        return vrstica;
    }));

    placilaNarocila.hidden = narocilo.payments.length === 0;
    document.getElementById("narocilo-placila-seznam").replaceChildren(...narocilo.payments.map(vrsticaPlacila));
}

async function naloziNarocilo() {
    try {
        narocilo = await apiZahteva("/orders/" + idNarocila + "/");
        prikaziNarocilo();
    } catch (napaka) {
        if (napaka.status === 403) {
            naPrijavo();
            return;
        }
        vsebinaNarocila.hidden = true;
        stanjeNarocila.hidden = false;
        stanjeNarocila.textContent = napaka.status === 404
            ? prevod("narocilo_ni_najdeno")
            : prevod("podatki_napaka") + " " + napaka.message;
    }
}

// Pošlje plačilo ali preklic in prikaže novo stanje naročila.
// Med zahtevo sta onemogočena oba gumba, ker bi se sočasni spremembi naročila na SQLite zaklenili.
async function spremeniNarocilo(dejanje, podatki, kljucUspeha) {
    gumbPlacila.disabled = true;
    gumbPreklica.disabled = true;
    sporociloNarocila.textContent = "";

    try {
        narocilo = await apiZahteva("/orders/" + idNarocila + "/" + dejanje + "/", { metoda: "POST", podatki: podatki });
        obrazecPlacila.reset();
        prikaziNarocilo();
        sporociloNarocila.textContent = prevod(kljucUspeha);
    } catch (napaka) {
        if (napaka.status === 403) {
            naPrijavo();
            return;
        }
        // Zavrnjena kartica: polja izpraznimo za nov poskus
        if (napaka.status === 402) {
            obrazecPlacila.reset();
        }
        sporociloNarocila.textContent = napaka.message;
        // Zavrnjeno plačilo se zabeleži, naročilo pa je bilo lahko spremenjeno tudi v drugem oknu
        if (napaka.status) {
            await naloziNarocilo();
        }
    } finally {
        gumbPlacila.disabled = false;
        gumbPreklica.disabled = false;
    }
}

obrazecPlacila.addEventListener("submit", function (dogodek) {
    dogodek.preventDefault();
    spremeniNarocilo("pay", {
        card_number: document.getElementById("kartica-stevilka").value,
        expiry: document.getElementById("kartica-velja").value,
        cvc: document.getElementById("kartica-cvc").value
    }, "placilo_uspelo");
});

gumbPreklica.addEventListener("click", function () {
    if (confirm(prevod("potrdi_preklic"))) {
        spremeniNarocilo("cancel", null, "narocilo_preklicano");
    }
});

// Naročilo ob zamenjavi jezika samo znova izpišemo, imena izdelkov ostanejo taka kot ob nakupu
document.addEventListener("esport-jezik", function () {
    sporociloNarocila.textContent = "";
    if (narocilo) {
        prikaziNarocilo();
    } else {
        naloziNarocilo();
    }
});

// Prvo nalaganje strani (ko so prevodi naloženi)
jezikNalozen.then(naloziNarocilo);
