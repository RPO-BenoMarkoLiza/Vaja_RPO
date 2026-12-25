// ESPORT - ZAČETNA STRAN
// Podatki: GET /api/products/

const najboljeOcenjeno = document.getElementById("domov-ocenjeno");
const novoVPonudbi = document.getElementById("domov-novo");

function prikaziRazdelek(razdelek, izdelki) {
    razdelek.hidden = izdelki.length === 0;
    razdelek.querySelector(".marko-izdelki").replaceChildren(...izdelki.slice(0, 4).map(karticaIzdelka));
}

async function naloziDomov() {
    let izdelki = [];
    try {
        izdelki = await apiZahteva("/products/");
    } catch (napaka) {
        // Brez izdelkov ostaneta razdelka skrita, kategorije in povezave pa delujejo
        console.error(napaka);
    }
    prikaziRazdelek(najboljeOcenjeno, izdelki
        .filter(izdelek => izdelek.review_count > 0)
        .sort((a, b) => b.rating_average - a.rating_average || b.review_count - a.review_count));
    prikaziRazdelek(novoVPonudbi, izdelki.sort((a, b) => b.id - a.id));
}

// Ob zamenjavi jezika naložimo prevedena imena
document.addEventListener("esport-jezik", naloziDomov);

// Prvo nalaganje strani (ko je jezik nastavljen tudi na backendu)
jezikNalozen.then(naloziDomov);
