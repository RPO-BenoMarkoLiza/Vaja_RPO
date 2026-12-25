// Pot do mape s prevodi
const mapaJezikov = new URL(
    "../marko-jeziki/",
    document.currentScript.src
);

// Izbirni meni za jezik
const izbiraJezika = document.getElementById("izbira-jezika");

// Podprti jeziki
const jeziki = ["sl", "en", "es"];

// Nazadnje naloženi prevodi (uporabijo jih tudi strani, ki vsebino dodajo kasneje)
let trenutniPrevodi = {};

// Prevod vseh elementov z oznako data-prevod znotraj podanega dela strani
function prevediElemente(koren) {
    koren.querySelectorAll("[data-prevod]").forEach(element => {
        const kljuc = element.dataset.prevod;

        if (trenutniPrevodi[kljuc] !== undefined) {
            element.textContent = trenutniPrevodi[kljuc];
        }
    });

    // Prevod besedila v vnosnih poljih (placeholder)
    koren.querySelectorAll("[data-prevod-placeholder]").forEach(element => {
        const kljuc = element.dataset.prevodPlaceholder;

        if (trenutniPrevodi[kljuc] !== undefined) {
            element.placeholder = trenutniPrevodi[kljuc];
        }
    });
}

// Prevod za besedila, ki jih nastavi JavaScript (če prevoda ni, vrne ključ)
function prevod(kljuc) {
    return trenutniPrevodi[kljuc] ?? kljuc;
}

// Funkcija za zamenjavo jezika
async function zamenjajJezik(jezik) {

    if (!jeziki.includes(jezik)) {
        jezik = "sl";
    }

    try {
        const odgovor = await fetch(
            new URL(jezik + ".json", mapaJezikov)
        );

        if (!odgovor.ok) {
            throw new Error("Napaka pri nalaganju jezika");
        }

        const prevodi = await odgovor.json();

        trenutniPrevodi = prevodi;
        prevediElemente(document);

        // Nastavitev jezika dokumenta
        document.documentElement.lang = jezik;

        // Shranjevanje izbranega jezika
        localStorage.setItem("esport-jezik", jezik);

        if (izbiraJezika) {
            izbiraJezika.value = jezik;
        }

        // Jezik sporočimo še backendu, da vrača prevedena imena in opise izdelkov
        if (typeof apiZahteva === "function" && preberiPiskotek("django_language") !== jezik) {
            await apiZahteva("/auth/language/", { metoda: "POST", podatki: { language: jezik } });
        }

    } catch (napaka) {
        console.error(napaka);
    }
}

// Zamenjava jezika ob izbiri
if (izbiraJezika) {
    izbiraJezika.addEventListener("change", async function () {
        await zamenjajJezik(this.value);

        // Strani z izdelki ob tem dogodku ponovno naložijo prevedene podatke
        document.dispatchEvent(new CustomEvent("esport-jezik", { detail: this.value }));
    });
}

// Nalaganje predhodno izbranega jezika
const shranjenJezik = localStorage.getItem("esport-jezik") || "sl";

// Obljuba, na katero počakajo strani z izdelki (da backend že pozna izbrani jezik)
const jezikNalozen = zamenjajJezik(shranjenJezik);