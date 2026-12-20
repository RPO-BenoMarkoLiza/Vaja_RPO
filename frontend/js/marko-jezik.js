// Pot do mape s prevodi
const mapaJezikov = new URL(
    "../marko-jeziki/",
    document.currentScript.src
);

// Izbirni meni za jezik
const izbiraJezika = document.getElementById("izbira-jezika");

// Podprti jeziki
const jeziki = ["sl", "en", "es"];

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

        // Prevod posameznih elementov
        document.querySelectorAll("[data-prevod]").forEach(element => {
            const kljuc = element.dataset.prevod;

            if (prevodi[kljuc] !== undefined) {
                element.textContent = prevodi[kljuc];
            }
        });

        // Nastavitev jezika dokumenta
        document.documentElement.lang = jezik;

        // Shranjevanje izbranega jezika
        localStorage.setItem("esport-jezik", jezik);

        if (izbiraJezika) {
            izbiraJezika.value = jezik;
        }

    } catch (napaka) {
        console.error(napaka);
    }
}

// Zamenjava jezika ob izbiri
if (izbiraJezika) {
    izbiraJezika.addEventListener("change", function () {
        zamenjajJezik(this.value);
    });
}

// Nalaganje predhodno izbranega jezika
const shranjenJezik = localStorage.getItem("esport-jezik") || "sl";

zamenjajJezik(shranjenJezik);