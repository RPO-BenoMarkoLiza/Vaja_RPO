// ESPORT - MOJA NAROČILA
// Podatki: GET /api/orders/ (samo naročila prijavljenega uporabnika, najnovejše je prvo)

const stanjeNarocil = document.getElementById("narocila-stanje");
const povezavaPonudbe = document.getElementById("narocila-ponudba");
const seznamNarocil = document.getElementById("narocila-seznam");

// Ena vrstica seznama vodi na stran naročila
function vrsticaNarocila(narocilo) {
    const element = document.createElement("li");
    element.className = "esport-narocilo-vrstica";

    const povezava = document.createElement("a");
    povezava.href = "narocilo.html?id=" + narocilo.id;
    povezava.className = "esport-narocilo-povezava";
    povezava.textContent = prevod("narocilo_st") + " " + narocilo.id;

    const datum = document.createElement("span");
    datum.textContent = oblikujDatum(narocilo.created_at);

    const status = document.createElement("span");
    status.className = "esport-oznaka";
    status.textContent = prevod("stanje_" + narocilo.status);

    const placilo = document.createElement("span");
    placilo.className = "esport-oznaka";
    placilo.textContent = stanjePlacila(narocilo);

    const znesek = document.createElement("span");
    znesek.className = "marko-cena";
    znesek.textContent = oblikujCeno(narocilo.total);

    element.append(povezava, datum, status, placilo, znesek);
    return element;
}

async function naloziNarocila() {
    try {
        const narocila = await apiZahteva("/orders/");
        const prazno = narocila.length === 0;
        stanjeNarocil.hidden = !prazno;
        stanjeNarocil.textContent = prevod("ni_narocil");
        povezavaPonudbe.hidden = !prazno;
        seznamNarocil.replaceChildren(...narocila.map(vrsticaNarocila));
    } catch (napaka) {
        if (napaka.status === 403) {
            naPrijavo();
            return;
        }
        stanjeNarocil.hidden = false;
        stanjeNarocil.textContent = prevod("podatki_napaka") + " " + napaka.message;
    }
}

// Ob zamenjavi jezika seznam izpišemo znova
document.addEventListener("esport-jezik", naloziNarocila);

// Prvo nalaganje strani (ko so prevodi naloženi)
jezikNalozen.then(naloziNarocila);
