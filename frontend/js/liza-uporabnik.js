/* LIZA - UPORABNISKI RACUN
Registracija, prijava, pozabljeno geslo in profil.
Obrazci so povezani z backendom prek js/esport-api.js (apiZahteva). */


// Pomožna funkcija za prikaz sporočila pod obrazcem
function prikaziSporocilo(element, besedilo, uspeh) {
    element.style.color = uspeh ? "green" : "red";
    element.textContent = besedilo;
}


// Stran, na katero se uporabnik vrne po prijavi ali registraciji (?naprej=izdelek.html?id=1).
// Dovolimo samo strani iz mape pages, da povezava ne more voditi na tuje spletno mesto.
const naprej = new URLSearchParams(window.location.search).get("naprej");
const veljavenNaprej = /^[a-z-]+\.html(\?[A-Za-z0-9=&_-]*)?$/.test(naprej || "") ? naprej : null;

// Cilj ohranimo tudi pri prehodu med prijavo in registracijo
if (veljavenNaprej) {
    document.querySelectorAll("a[href='prijava.html'], a[href='registracija.html']").forEach(povezava => {
        povezava.href += "?naprej=" + encodeURIComponent(veljavenNaprej);
    });
}


// 1. REGISTRACIJA
const registracijaForm = document.querySelector("#registracija-form");

if (registracijaForm) {
    registracijaForm.addEventListener("submit", async function(event) {

        // Preprečimo oddajo obrazca, da lahko preverimo vnesene podatke
        event.preventDefault();

        // Pridobitev vnesenih vrednosti
        const email = document.querySelector("#registracija-email").value.trim();
        const geslo = document.querySelector("#registracija-geslo").value;
        const ponovitev = document.querySelector("#registracija-ponovitev").value;

        // Prikazovanje sporočila o napaki ali uspehu
        const sporocilo = document.querySelector("#registracija-sporocilo");
        sporocilo.textContent = ""; // Izbris prejšnjega sporočila

        // Preverjanje, ali se gesli ujemata
        if (geslo !== ponovitev) {
            prikaziSporocilo(sporocilo, "Gesli se ne ujemata.", false);
            return;
        }

        // Preverjanje dolžine gesla
        if (geslo.length < 8) {
            prikaziSporocilo(sporocilo, "Geslo mora vsebovati vsaj 8 znakov.", false);
            return;
        }

        // Ustvarjanje računa na backendu (uporabnik je nato samodejno prijavljen)
        try {
            await apiZahteva("/auth/register/", {
                metoda: "POST",
                podatki: { email: email, password: geslo }
            });
            prikaziSporocilo(sporocilo, "Račun je ustvarjen. Preusmerjam ...", true);
            setTimeout(() => { window.location.href = veljavenNaprej || "profil.html"; }, 800);
        } catch (napaka) {
            prikaziSporocilo(sporocilo, napaka.message, false);
        }
    });

}


// 2. PRIJAVA
const prijavaForm = document.querySelector("#prijava-form");

if (prijavaForm) {
    prijavaForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const sporocilo = document.querySelector("#prijava-sporocilo");
        const email = document.querySelector("#prijava-email").value.trim();
        const geslo = document.querySelector("#prijava-geslo").value;

        try {
            await apiZahteva("/auth/login/", {
                metoda: "POST",
                podatki: { email: email, password: geslo }
            });
            prikaziSporocilo(sporocilo, "Prijava je uspela.", true);
            setTimeout(() => { window.location.href = veljavenNaprej || "../index.html"; }, 600);
        } catch (napaka) {
            prikaziSporocilo(sporocilo, "Napačen email ali geslo.", false);
        }
    });

}


// 3. POZABLJENO GESLO
// Brez parametrov: vnos emaila. S parametroma ?uid=...&token=... (povezava iz emaila): vnos novega gesla.
const pozabljenoForm = document.querySelector("#pozabljeno-form");

if (pozabljenoForm) {
    const parametri = new URLSearchParams(window.location.search);
    const uid = parametri.get("uid");
    const zeton = parametri.get("token");
    const poljeEmail = document.querySelector("#pozabljeno-email");

    if (uid && zeton) {
        // Email ni potreben, namesto njega vprašamo za novo geslo
        poljeEmail.type = "password";
        poljeEmail.placeholder = "Vnesi novo geslo";
        poljeEmail.minLength = 8;
        poljeEmail.previousElementSibling.innerHTML = "<b>Novo geslo</b>";
        pozabljenoForm.querySelector(".liza-uporabnik-besedilo").textContent =
            "Vpišite novo geslo za svoj račun.";
        pozabljenoForm.querySelector("button[type='submit']").textContent = "Shrani novo geslo";
    }

    pozabljenoForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const sporocilo = document.querySelector("#pozabljeno-sporocilo");

        try {
            if (uid && zeton) {
                await apiZahteva("/auth/password/reset/confirm/", {
                    metoda: "POST",
                    podatki: { uid: uid, token: zeton, new_password: poljeEmail.value }
                });
                prikaziSporocilo(sporocilo, "Geslo je spremenjeno. Zdaj se lahko prijavite.", true);
            } else {
                await apiZahteva("/auth/password/reset/", {
                    metoda: "POST",
                    podatki: { email: poljeEmail.value.trim() }
                });
                prikaziSporocilo(sporocilo,
                    "Če račun obstaja, smo na email poslali povezavo za ponastavitev gesla.", true);
            }
        } catch (napaka) {
            prikaziSporocilo(sporocilo, napaka.message, false);
        }
    });

}


// 4. PROFIL
// Podatke naložimo z GET /api/auth/me/ in jih shranimo s PATCH /api/auth/me/
const profilForm = document.querySelector("#profil-form");

if (profilForm) {
    // Povezava med polji obrazca in polji v API-ju
    const poljaProfila = {
        ime: "first_name",
        priimek: "last_name",
        email: "email",
        naslov: "address",
        postna_stevilka: "postal_code",
        posta: "city",
        telefon: "phone"
    };
    const sporocilo = document.querySelector("#profil-sporocilo");

    function izpolniObrazec(uporabnik) {
        Object.entries(poljaProfila).forEach(([idPolja, poljeApi]) => {
            document.getElementById(idPolja).value = uporabnik[poljeApi] || "";
        });
    }

    // Neprijavljenega uporabnika preusmerimo na prijavo
    trenutniUporabnik().then(uporabnik => {
        if (!uporabnik) {
            window.location.href = "prijava.html";
            return;
        }
        izpolniObrazec(uporabnik);
    });

    profilForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const podatki = {};
        Object.entries(poljaProfila).forEach(([idPolja, poljeApi]) => {
            podatki[poljeApi] = document.getElementById(idPolja).value.trim();
        });

        try {
            const uporabnik = await apiZahteva("/auth/me/", { metoda: "PATCH", podatki: podatki });
            izpolniObrazec(uporabnik);
            prikaziSporocilo(sporocilo, "Spremembe so shranjene.", true);
        } catch (napaka) {
            prikaziSporocilo(sporocilo, napaka.message, false);
        }
    });

    // Gumb Prekliči vrne shranjene podatke
    profilForm.addEventListener("reset", async function(event) {
        event.preventDefault();
        const uporabnik = await trenutniUporabnik();
        if (uporabnik) {
            izpolniObrazec(uporabnik);
        }
        sporocilo.textContent = "";
    });
}
