// ESPORT - BLAGAJNA
// Podatki: GET /api/cart/ in GET /api/auth/me/, oddaja naročila: POST /api/orders/
// S kartico se plača šele na strani naročila (narocilo.html).

const stanjeBlagajne = document.getElementById("blagajna-stanje");
const obrazecBlagajne = document.getElementById("blagajna-obrazec");
const vrsticeBlagajne = document.getElementById("blagajna-vrstice");
const skupajBlagajne = document.getElementById("blagajna-skupaj");
const gumbOddaje = document.getElementById("blagajna-oddaj");
const sporociloBlagajne = document.getElementById("blagajna-sporocilo");

// Naslov iz profila vpišemo samo enkrat, da ne prepišemo uporabnikovih sprememb
let naslovIzpolnjen = false;

function izpolniNaslov(uporabnik) {
    if (naslovIzpolnjen) {
        return;
    }
    const polja = obrazecBlagajne.elements;
    polja.full_name.value = (uporabnik.first_name + " " + uporabnik.last_name).trim();
    polja.address.value = uporabnik.address;
    polja.postal_code.value = uporabnik.postal_code;
    polja.city.value = uporabnik.city;
    naslovIzpolnjen = true;
}

function vrsticaBlagajne(vrstica) {
    const element = vrsticaPostavke(vrstica.product.name, vrstica.quantity,
        vrstica.product.price, vrstica.line_total);
    if (!vrstica.is_available) {
        const zaloga = document.createElement("strong");
        zaloga.textContent = prevod("razprodano");
        element.firstChild.append(" – ", zaloga);
    }
    return element;
}

async function naloziBlagajno() {
    try {
        const [kosarica, uporabnik] = await Promise.all([apiZahteva("/cart/"), apiZahteva("/auth/me/")]);

        // Oddaja naročila izprazni košarico in sama odpre stran naročila
        if (gumbOddaje.disabled) {
            return;
        }
        if (kosarica.items.length === 0) {
            window.location.replace("kosarica.html");
            return;
        }

        izpolniNaslov(uporabnik);
        vrsticeBlagajne.replaceChildren(...kosarica.items.map(vrsticaBlagajne));
        skupajBlagajne.textContent = oblikujCeno(kosarica.total);
        stanjeBlagajne.hidden = true;
        obrazecBlagajne.hidden = false;
    } catch (napaka) {
        if (napaka.status === 403) {
            naPrijavo();
            return;
        }
        obrazecBlagajne.hidden = true;
        stanjeBlagajne.hidden = false;
        stanjeBlagajne.textContent = prevod("podatki_napaka") + " " + napaka.message;
    }
}

obrazecBlagajne.addEventListener("submit", async function (dogodek) {
    dogodek.preventDefault();
    gumbOddaje.disabled = true;
    sporociloBlagajne.textContent = "";

    try {
        const narocilo = await apiZahteva("/orders/", {
            metoda: "POST",
            podatki: Object.fromEntries(new FormData(obrazecBlagajne))
        });
        // Gumb "Nazaj" naj ne vodi na blagajno s prazno košarico
        window.location.replace("narocilo.html?id=" + narocilo.id);
    } catch (napaka) {
        if (napaka.status === 403) {
            naPrijavo();
            return;
        }
        sporociloBlagajne.textContent = napaka.message;
        gumbOddaje.disabled = false;
        // Če je naročilo zavrnil API, se je košarica ali zaloga lahko spremenila
        if (napaka.status) {
            naloziBlagajno();
        }
    }
});

// Ob zamenjavi jezika naložimo prevedena imena
document.addEventListener("esport-jezik", function () {
    sporociloBlagajne.textContent = "";
    naloziBlagajno();
});

// Prvo nalaganje strani (ko je jezik nastavljen tudi na backendu)
jezikNalozen.then(naloziBlagajno);
