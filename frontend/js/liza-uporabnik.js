/* LIZA - UPORABNISKI RACUN
Registracija, prijava, pozabljeno geslo*/


// 1. REGISTRACIJA
const registracijaForm = document.querySelector("#registracija-form");

if (registracijaForm) {
    registracijaForm.addEventListener("submit", function(event) {

        // Preprečimoz oddajo obrazca, da lahko preverimo vnesene podatke
        event.preventDefault();

        // Pridobitev vnesenih vrednosti 
        const email = document.querySelector("#registracija-email").value.trim();
        const geslo = document.querySelector("#registracija-geslo").value;
        const ponovitev = document.querySelector("#registracija-ponovitev").value;

        // Prikazovanje sporočila o napaki ali uspehu
        const sporocilo = document.querySelector("#registracija-sporocilo");

        sporocilo.textContent = ""; // Izbris prejšnjega sporočila
        sporocilo.style.color = "red";

        // Preverjanje, ali se gesli ujemata
        if (geslo !== ponovitev) {
            sporocilo.textContent = "Gesli se ne ujemata.";
            return;
        }

        // Preverjanje dolžine gesla
        if (geslo.length < 8) {
            sporocilo.textContent = "Geslo mora vsebovati vsaj 8 znakov.";
            return;
        }
    });

}


// 2. PRIJAVA
const prijavaForm = document.querySelector("#prijava-form");

if (prijavaForm) {
    prijavaForm.addEventListener("submit", function(event) {
        event.preventDefault();

        const sporocilo = document.querySelector("#prijava-sporocilo");

        sporocilo.style.color = "red";
        sporocilo.textContent = "";

        // Brskalnik pred tem preveri obvezna polja
        sporocilo.style.color = "green";
        sporocilo.textContent =
            "Obrazec je pravilno izpolnjen. Prijava še ni povezana z backendom.";
    });

}


// 3. POZABLJENO GESLO
const pozabljenoForm = document.querySelector("#pozabljeno-form");

if (pozabljenoForm) {
    pozabljenoForm.addEventListener("submit", function(event) {
        event.preventDefault();

        const sporocilo = document.querySelector("#pozabljeno-sporocilo");

        sporocilo.style.color = "green";
        sporocilo.textContent =
            "Na email smo vam poslali povezavo za ponastavitev gesla.";
    });

}
