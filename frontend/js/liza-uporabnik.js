/* LIZA - UPORABNISKI RACUN
Registracija, prijava, pozabljeno geslo in profil.
Obrazci so povezani z backendom prek js/esport-api.js (apiZahteva). */


// Sporočilo pod obrazcem. Zaradi oznake data-prevod se ob zamenjavi jezika prevede samo.
function prikaziSporocilo(element, kljuc, uspeh) {
    element.dataset.prevod = kljuc;
    element.textContent = prevod(kljuc);
    element.classList.toggle("esport-uspeh", uspeh);
}

// Besedilo brez ključa prevoda (napaka iz API-ja) ali prazno sporočilo
function prikaziBesedilo(element, besedilo) {
    delete element.dataset.prevod;
    element.textContent = besedilo;
    element.classList.remove("esport-uspeh");
}

// Oddaja obrazca: med zahtevo gumb ni aktiven, napako iz API-ja izpišemo nad njim.
// Funkcija oddaj dobi element za sporočilo in pošlje podatke.
function obOddaji(obrazec, oddaj) {
    const sporocilo = obrazec.querySelector(".esport-sporocilo");
    const gumb = obrazec.querySelector("button[type='submit']");

    obrazec.addEventListener("submit", async function(event) {
        event.preventDefault();
        prikaziBesedilo(sporocilo, "");
        gumb.disabled = true;
        try {
            await oddaj(sporocilo);
        } catch (napaka) {
            prikaziBesedilo(sporocilo, napaka.message);
        } finally {
            gumb.disabled = false;
        }
    });

    // Napaka iz API-ja je v prejšnjem jeziku, prevoda zanjo pa nimamo
    document.addEventListener("esport-jezik", function() {
        if (!sporocilo.dataset.prevod) {
            prikaziBesedilo(sporocilo, "");
        }
    });
}


// Stran, na katero se uporabnik vrne po prijavi ali registraciji (?naprej=izdelek.html?id=1).
// Dovolimo samo strani iz mape pages, da povezava ne more voditi na tuje spletno mesto.
const naprej = new URLSearchParams(window.location.search).get("naprej");
const veljavenNaprej = /^[a-z-]+\.html(\?[A-Za-z0-9=&_%+.*-]*)?$/.test(naprej || "") ? naprej : null;

// Cilj ohranimo tudi pri prehodu med prijavo in registracijo
if (veljavenNaprej) {
    document.querySelectorAll("a[href='prijava.html'], a[href='registracija.html']").forEach(povezava => {
        povezava.href += "?naprej=" + encodeURIComponent(veljavenNaprej);
    });
}


// 1. REGISTRACIJA
const registracijaForm = document.querySelector("#registracija-form");

if (registracijaForm) {
    obOddaji(registracijaForm, async function(sporocilo) {
        const email = document.querySelector("#registracija-email").value.trim();
        const geslo = document.querySelector("#registracija-geslo").value;

        if (geslo !== document.querySelector("#registracija-ponovitev").value) {
            prikaziSporocilo(sporocilo, "gesli_razlicni", false);
            return;
        }

        // Ustvarjanje računa na backendu (uporabnik je nato samodejno prijavljen)
        await apiZahteva("/auth/register/", {
            metoda: "POST",
            podatki: { email: email, password: geslo }
        });
        prikaziSporocilo(sporocilo, "racun_ustvarjen", true);
        setTimeout(() => { window.location.href = veljavenNaprej || "profil.html"; }, 800);
    });
}


// 2. PRIJAVA
const prijavaForm = document.querySelector("#prijava-form");

if (prijavaForm) {
    obOddaji(prijavaForm, async function(sporocilo) {
        const email = document.querySelector("#prijava-email").value.trim();
        const geslo = document.querySelector("#prijava-geslo").value;

        try {
            await apiZahteva("/auth/login/", {
                metoda: "POST",
                podatki: { email: email, password: geslo }
            });
        } catch (napaka) {
            // Pri drugih napakah (npr. napaka strežnika) podatki za prijavo niso nujno napačni
            if (napaka.status !== 400) {
                throw napaka;
            }
            prikaziSporocilo(sporocilo, "prijava_napacna", false);
            return;
        }
        prikaziSporocilo(sporocilo, "prijava_uspela", true);
        setTimeout(() => { window.location.href = veljavenNaprej || "../index.html"; }, 600);
    });
}


// 3. POZABLJENO GESLO
// Brez parametrov: vnos emaila. S parametroma ?uid=...&token=... (povezava iz emaila): vnos novega gesla.
const pozabljenoForm = document.querySelector("#pozabljeno-form");

if (pozabljenoForm) {
    const novoGesloForm = document.querySelector("#novo-geslo-form");
    const parametri = new URLSearchParams(window.location.search);
    const uid = parametri.get("uid");
    const zeton = parametri.get("token");

    if (uid && zeton) {
        pozabljenoForm.hidden = true;
        novoGesloForm.hidden = false;
    }

    obOddaji(pozabljenoForm, async function(sporocilo) {
        await apiZahteva("/auth/password/reset/", {
            metoda: "POST",
            podatki: { email: document.querySelector("#pozabljeno-email").value.trim() }
        });
        prikaziSporocilo(sporocilo, "povezava_poslana", true);
    });

    obOddaji(novoGesloForm, async function(sporocilo) {
        await apiZahteva("/auth/password/reset/confirm/", {
            metoda: "POST",
            podatki: { uid: uid, token: zeton, new_password: document.querySelector("#novo-geslo").value }
        });
        novoGesloForm.reset();
        prikaziSporocilo(sporocilo, "geslo_spremenjeno", true);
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

    function izpolniObrazec(uporabnik) {
        Object.entries(poljaProfila).forEach(([idPolja, poljeApi]) => {
            document.getElementById(idPolja).value = uporabnik[poljeApi] || "";
        });
    }

    // Neprijavljenega uporabnika preusmerimo na prijavo
    trenutniUporabnik().then(uporabnik => {
        if (!uporabnik) {
            naPrijavo();
            return;
        }
        izpolniObrazec(uporabnik);
    });

    obOddaji(profilForm, async function(sporocilo) {
        const podatki = {};
        Object.entries(poljaProfila).forEach(([idPolja, poljeApi]) => {
            podatki[poljeApi] = document.getElementById(idPolja).value.trim();
        });

        izpolniObrazec(await apiZahteva("/auth/me/", { metoda: "PATCH", podatki: podatki }));
        prikaziSporocilo(sporocilo, "spremembe_shranjene", true);
    });

    // Gumb Prekliči vrne shranjene podatke
    profilForm.addEventListener("reset", async function(event) {
        event.preventDefault();
        const uporabnik = await trenutniUporabnik();
        if (uporabnik) {
            izpolniObrazec(uporabnik);
        }
        prikaziBesedilo(profilForm.querySelector(".esport-sporocilo"), "");
    });
}
