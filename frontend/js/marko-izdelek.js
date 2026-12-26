// MARKO - PODROBNOSTI IZDELKOV
// Podatki se berejo iz backenda: GET /api/products/<id>/ in /api/products/<id>/reviews/

// Pridobivanje ID-ja izdelka iz spletnega naslova
const parametri = new URLSearchParams(window.location.search);
const idIzdelka = Number(parametri.get("id"));

const obrazecNakupa = document.querySelector("#izdelek-nakup");
const sporociloNakupa = document.querySelector("#izdelek-sporocilo");

async function naloziIzdelek() {
    sporociloNakupa.textContent = "";
    try {
        const izdelek = await apiZahteva("/products/" + idIzdelka + "/");

        document.title = izdelek.name + " | ESport";
        document.querySelector("#izdelek-ime").textContent = izdelek.name;
        document.querySelector("#izdelek-opis").textContent = izdelek.description;
        document.querySelector("#izdelek-kategorija").textContent = izdelek.category.name;
        document.querySelector("#izdelek-cena").textContent = oblikujCeno(izdelek.price);

        const zaloga = document.querySelector("#izdelek-zaloga");
        zaloga.dataset.prevod = izdelek.stock > 0 ? "na_zalogi" : "ni_zaloge";
        zaloga.textContent = izdelek.stock > 0 ? izdelek.stock + " kos" : "ni na zalogi";
        if (izdelek.stock > 0) {
            zaloga.removeAttribute("data-prevod");
        }

        document.querySelector("#izdelek-dodaj").disabled = izdelek.stock === 0;

        const slika = document.querySelector("#izdelek-slika");
        slika.src = slikaIzdelka(izdelek);
        slika.alt = izdelek.name;
        slika.hidden = false;

        document.querySelector("#izdelek-ocena").textContent = izdelek.review_count
            ? zvezdice(izdelek.rating_average) + " " + izdelek.rating_average + " / 5 (" + izdelek.review_count + ")"
            : "";

        await naloziMnenja();

        if (typeof prevediElemente === "function") {
            prevediElemente(document);
        }
    } catch (napaka) {
        document.querySelector("#izdelek-ime").textContent = "Izdelek ni bil najden";
        document.querySelector("#izdelek-opis").textContent = "Vrnite se na ponudbo in izberite izdelek.";
    }
}

async function naloziMnenja() {
    const mnenja = await apiZahteva("/products/" + idIzdelka + "/reviews/");
    const seznam = document.querySelector("#izdelek-mnenja");
    seznam.innerHTML = "";

    if (mnenja.length === 0) {
        const prazno = document.createElement("li");
        prazno.dataset.prevod = "ni_ocen";
        prazno.textContent = "Izdelek še nima ocen.";
        seznam.appendChild(prazno);
        return;
    }

    mnenja.forEach(mnenje => {
        const vrstica = document.createElement("li");
        const glava = document.createElement("strong");
        glava.textContent = zvezdice(mnenje.rating) + "  " + mnenje.author;
        const besedilo = document.createElement("p");
        besedilo.textContent = mnenje.comment;
        vrstica.append(glava, besedilo);
        seznam.appendChild(vrstica);
    });
}

obrazecNakupa.addEventListener("submit", function (dogodek) {
    dogodek.preventDefault();
    dodajVKosarico(idIzdelka, document.querySelector("#izdelek-kolicina").value, sporociloNakupa);
});

(typeof jezikNalozen !== "undefined" ? jezikNalozen : Promise.resolve()).then(naloziIzdelek);
document.addEventListener("esport-jezik", naloziIzdelek);
