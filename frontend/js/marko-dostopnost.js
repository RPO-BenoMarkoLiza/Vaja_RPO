// Izbirni meni za barvno temo
const izbiraTeme = document.getElementById("izbira-teme");

// Podprte barvne teme
const teme = ["obicajna", "kontrast", "mono"];

// Funkcija za zamenjavo barvne teme
function zamenjajTemo(tema) {

    if (!teme.includes(tema)) {
        tema = "obicajna";
    }

    document.documentElement.dataset.tema = tema;

    // Shranjevanje izbrane teme
    localStorage.setItem("esport-tema", tema);

    if (izbiraTeme) {
        izbiraTeme.value = tema;
    }
}

// Zamenjava teme ob izbiri
if (izbiraTeme) {
    izbiraTeme.addEventListener("change", function () {
        zamenjajTemo(this.value);
    });
}

// Nalaganje predhodno izbrane teme
const shranjenaTema = localStorage.getItem("esport-tema") || "obicajna";

zamenjajTemo(shranjenaTema);