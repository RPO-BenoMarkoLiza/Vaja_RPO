// ESPORT - POSLOVALNICE
// Podatki: GET /api/stores/?city=<kraj>

const izbiraKraja = document.getElementById("poslovalnice-kraj");
const seznamPoslovalnic = document.getElementById("poslovalnice-seznam");
const stanjePoslovalnic = document.getElementById("poslovalnice-stanje");
const predlogaPoslovalnice = document.getElementById("poslovalnica");

function vrsticaPoslovalnice(poslovalnica) {
    const vrstica = predlogaPoslovalnice.content.cloneNode(true);
    vrstica.querySelector("h2").textContent = poslovalnica.name;
    vrstica.querySelector("address").textContent = poslovalnica.address + "\n"
        + poslovalnica.postal_code + " " + poslovalnica.city;

    // Odpiralni čas in telefon v administraciji nista obvezna
    const cas = vrstica.querySelector(".poslovalnica-cas");
    cas.textContent = poslovalnica.opening_hours;
    cas.parentElement.hidden = !poslovalnica.opening_hours;

    const telefon = vrstica.querySelector(".poslovalnica-telefon");
    telefon.textContent = poslovalnica.phone;
    telefon.href = "tel:" + poslovalnica.phone.replaceAll(" ", "");
    telefon.closest("div").hidden = !poslovalnica.phone;

    const zemljevid = vrstica.querySelector(".poslovalnica-zemljevid");
    zemljevid.querySelector(".skrito").textContent = ": " + poslovalnica.name;
    if (poslovalnica.latitude && poslovalnica.longitude) {
        zemljevid.href = "https://www.openstreetmap.org/?mlat=" + poslovalnica.latitude + "&mlon=" + poslovalnica.longitude
            + "#map=17/" + poslovalnica.latitude + "/" + poslovalnica.longitude;
    } else {
        zemljevid.remove();
    }

    prevediElemente(vrstica);
    return vrstica;
}

async function naloziPoslovalnice() {
    const kraj = izbiraKraja.value;
    try {
        const poslovalnice = await apiZahteva("/stores/?city=" + encodeURIComponent(kraj));
        // Med čakanjem je uporabnik lahko izbral drug kraj
        if (kraj !== izbiraKraja.value) {
            return;
        }
        // Kraje za izbiro preberemo iz prvega, celotnega seznama
        if (izbiraKraja.length === 1) {
            const kraji = new Set(poslovalnice.map(poslovalnica => poslovalnica.city));
            izbiraKraja.append(...[...kraji].map(ime => new Option(ime)));
        }
        seznamPoslovalnic.replaceChildren(...poslovalnice.map(vrsticaPoslovalnice));
        stanjePoslovalnic.hidden = poslovalnice.length > 0;
        stanjePoslovalnic.textContent = prevod("ni_poslovalnic");
    } catch (napaka) {
        seznamPoslovalnic.replaceChildren();
        stanjePoslovalnic.hidden = false;
        stanjePoslovalnic.textContent = prevod("podatki_napaka") + " " + napaka.message;
    }
}

izbiraKraja.addEventListener("change", naloziPoslovalnice);

// Ob zamenjavi jezika seznam izpišemo znova
document.addEventListener("esport-jezik", naloziPoslovalnice);

// Prvo nalaganje strani (ko so prevodi naloženi)
jezikNalozen.then(naloziPoslovalnice);
