
// MARKO - PODROBNOSTI IZDELKOV

// Začasni podatki za testiranje
const izdelki = [
    {
        id: 1,
        ime: "Nogometna žoga",
        opis: "Kakovostna nogometna žoga za trening in rekreativno igranje nogometa na zunanjih igriščih.",
        kategorija: "Nogomet",
        uporaba: "Trening in rekreacija",
        cena: "24,99 €"
    },
    {
        id: 2,
        ime: "Tekaški copati",
        opis: "Udobni in lahki športni copati, primerni za vsakodnevni tek in rekreativno vadbo.",
        kategorija: "Tek",
        uporaba: "Tek in športna vadba",
        cena: "69,99 €"
    },
    {
        id: 3,
        ime: "Fitnes uteži",
        opis: "Uteži za krepitev mišic in izvajanje različnih vaj doma ali v fitnes centru.",
        kategorija: "Fitnes",
        uporaba: "Vadba za moč",
        cena: "34,99 €"
    }
];

// Pridobivanje ID-ja izdelka iz spletnega naslova
const parametri = new URLSearchParams(window.location.search);
const idIzdelka = Number(parametri.get("id"));

// Iskanje izbranega izdelka
const izbraniIzdelek = izdelki.find(izdelek => izdelek.id === idIzdelka);

// Prikaz podatkov izbranega izdelka
if (izbraniIzdelek) {
    document.querySelector("#izdelek-ime").textContent = izbraniIzdelek.ime;
    document.querySelector("#izdelek-opis").textContent = izbraniIzdelek.opis;
    document.querySelector("#izdelek-kategorija").textContent = izbraniIzdelek.kategorija;
    document.querySelector("#izdelek-uporaba").textContent = izbraniIzdelek.uporaba;
    document.querySelector("#izdelek-cena").textContent = izbraniIzdelek.cena;
} else {
    document.querySelector("#izdelek-ime").textContent = "Izdelek ni bil najden";
    document.querySelector("#izdelek-opis").textContent = "Vrnite se na ponudbo in izberite izdelek.";
}
