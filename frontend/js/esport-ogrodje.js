// ESPORT - SKUPNO OGRODJE STRANI (glava, meni in noga)
//
// Ta skripta mora biti prva: jezik, tema in košarica ob nalaganju že iščejo elemente v glavi.
// Stran potrebuje le <header id="esport-glava"> in <footer id="esport-noga">.

const osnovaStrani = new URL("../", document.currentScript.src);

// Polni naslov strani ali slike; deluje z začetne strani in iz mape pages, npr. naslovStrani("pages/izdelki.html")
function naslovStrani(pot) {
    return new URL(pot, osnovaStrani).href;
}

const IKONE = {
    meni: '<path d="M4 7h16M4 12h16M4 17h16"/>',
    iskanje: '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>',
    racun: '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c.8-4 3.7-6 7.5-6s6.7 2 7.5 6"/>',
    kosarica: '<path d="M2.5 4H5l2.3 11.5h10.9L20.5 7.5H5.8"/><circle cx="9" cy="19.5" r="1.3"/><circle cx="16.5" cy="19.5" r="1.3"/>',
    dodaj: '<path d="M2.5 4H5l2.3 11.5h10.9l1-3.5M5.8 7.5H11M17.5 3v7M14 6.5h7"/><circle cx="9" cy="19.5" r="1.3"/><circle cx="16.5" cy="19.5" r="1.3"/>',
    zapri: '<path d="M6 6l12 12M18 6 6 18"/>'
};

function ikona(ime) {
    return '<svg class="esport-ikona" viewBox="0 0 24 24" aria-hidden="true">' + IKONE[ime] + "</svg>";
}

// Oznake kategorij so hkrati ključi prevodov
const kategorijeMenija = Object.entries({
    nogomet: "Nogomet", kosarka: "Košarka", fitnes: "Fitnes",
    tek: "Tek", pohodnistvo: "Pohodništvo", kolesarjenje: "Kolesarjenje"
});

function povezavaMenija(pot, kljuc, napis) {
    return `<li><a href="${naslovStrani(pot)}" data-prevod="${kljuc}">${napis}</a></li>`;
}

const povezaveKategorij = kategorijeMenija
    .map(([oznaka, napis]) => povezavaMenija("pages/izdelki.html?kategorija=" + oznaka, oznaka, napis))
    .join("");

const glavaStrani = document.getElementById("esport-glava");

glavaStrani.innerHTML = `
<div class="esport-pas">
    <div class="esport-sirina">
        <p data-prevod="opis_trgovine">Spletna trgovina s športno opremo</p>
        <label for="izbira-jezika" data-prevod="jezik">Jezik</label>
        <select id="izbira-jezika">
            <option value="sl">Slovenščina</option>
            <option value="en">English</option>
            <option value="es">Español</option>
        </select>
        <label for="izbira-teme" data-prevod="tema">Tema</label>
        <select id="izbira-teme">
            <option value="obicajna" data-prevod="obicajna">Običajna</option>
            <option value="kontrast" data-prevod="kontrast">Visok kontrast</option>
            <option value="mono" data-prevod="mono">Monokromatska</option>
        </select>
    </div>
</div>

<div class="marko-menu esport-sirina">
    <button id="glava-meni" type="button" class="esport-glava-gumb" aria-expanded="false" aria-controls="glava-navigacija">
        ${ikona("meni")}<span id="glava-meni-napis" class="skrito" data-prevod="meni">Meni</span>
    </button>

    <a href="${naslovStrani("index.html")}" class="esport-logotip"><span>E</span>Sport</a>

    <form id="glava-iskanje" class="esport-iskanje" role="search" action="${naslovStrani("pages/izdelki.html")}">
        <label for="iskanje" class="skrito" data-prevod="iskanje">Iskanje izdelkov ...</label>
        <input id="iskanje" name="iskanje" type="search" autocomplete="off"
               placeholder="Iskanje izdelkov ..." data-prevod-placeholder="iskanje">
        <button type="submit">${ikona("iskanje")}<span class="skrito" data-prevod="isci">Išči</span></button>
    </form>

    <div class="esport-racun">
        <button id="glava-racun" type="button" class="esport-glava-gumb" aria-expanded="false" aria-controls="meni-racuna">
            ${ikona("racun")}<span class="esport-glava-napis" data-prevod="racun">Račun</span>
        </button>
        <div id="meni-racuna" class="esport-spustni" hidden>
            <ul data-seja="gost">
                <li><a data-prijava="prijava.html" data-prevod="prijava">Prijava</a></li>
                <li><a data-prijava="registracija.html" data-prevod="registracija">Registracija</a></li>
            </ul>
            <ul data-seja="uporabnik" hidden>
                <li id="glava-uporabnik" class="esport-uporabnik"></li>
                ${povezavaMenija("pages/profil.html", "profil", "Moj profil")}
                ${povezavaMenija("pages/stara-narocila.html", "moja_narocila", "Moja naročila")}
                <li><button id="glava-odjava" type="button" data-prevod="odjava">Odjava</button></li>
            </ul>
        </div>
    </div>

    <div class="esport-kosarica-meni">
        <a id="glava-kosarica" href="${naslovStrani("pages/kosarica.html")}" class="esport-glava-gumb">
            ${ikona("kosarica")}<span class="esport-glava-napis" data-prevod="kosarica">Košarica</span><span
                id="glava-kosarica-stevilo" class="skrito"></span><span
                id="glava-kosarica-znacka" class="esport-znacka" aria-hidden="true" hidden></span>
        </a>
        <section id="spustna-kosarica" class="esport-spustni" aria-labelledby="spustna-naslov" hidden>
            <div class="esport-spustna-glava">
                <h2 id="spustna-naslov" data-prevod="kosarica">Košarica</h2>
                <p id="spustna-sporocilo" class="esport-sporocilo" aria-live="polite"></p>
                <button id="spustna-zapri" type="button" class="esport-glava-gumb">
                    ${ikona("zapri")}<span class="skrito" data-prevod="zapri">Zapri</span>
                </button>
            </div>
            <div id="spustna-prazna" class="esport-spustna-prazna">
                <p id="spustna-stanje" data-prevod="nalagam_kosarico">Nalagam košarico ...</p>
                <a id="spustna-prijava" class="marko-gumb" data-prijava="prijava.html" data-prevod="prijava" hidden>Prijava</a>
                <a id="spustna-ponudba" class="marko-gumb" href="${naslovStrani("pages/izdelki.html")}"
                   data-prevod="poglej_izdelke" hidden>Poglej izdelke</a>
            </div>
            <div id="spustna-vsebina" hidden>
                <ul id="spustna-vrstice" class="esport-kosarica"></ul>
                <div class="esport-spustna-noga">
                    <p class="esport-vsota"><span data-prevod="skupaj">Skupaj</span> <span id="spustna-skupaj" class="marko-cena"></span></p>
                    <a href="${naslovStrani("pages/kosarica.html")}" class="marko-gumb esport-gumb-obroba" data-prevod="odpri_kosarico">Odpri košarico</a>
                    <a id="spustna-blagajna" class="marko-gumb esport-gumb-nakup" data-prevod="na_blagajno">Na blagajno</a>
                </div>
            </div>
        </section>
    </div>
</div>

<nav id="glava-navigacija" class="esport-navigacija" aria-labelledby="glava-meni-napis" hidden>
    <ul class="esport-sirina">
        ${povezavaMenija("pages/izdelki.html", "izdelki", "Izdelki")}
        ${povezaveKategorij}
        ${povezavaMenija("pages/poslovalnice.html", "poslovalnice", "Poslovalnice")}
    </ul>
</nav>`;

document.getElementById("esport-noga").innerHTML = `
<div class="esport-sirina esport-noga-stolpci">
    <div>
        <a href="${naslovStrani("index.html")}" class="esport-logotip"><span>E</span>Sport</a>
        <p data-prevod="opis_trgovine">Spletna trgovina s športno opremo</p>
    </div>
    <div>
        <h2 data-prevod="kategorije">Kategorije izdelkov</h2>
        <ul class="esport-noga-kategorije">${povezaveKategorij}</ul>
    </div>
    <div>
        <h2 data-prevod="trgovina">Trgovina</h2>
        <ul>
            ${povezavaMenija("pages/izdelki.html", "vsi_izdelki", "Vsi izdelki")}
            ${povezavaMenija("pages/poslovalnice.html", "poslovalnice", "Poslovalnice")}
            ${povezavaMenija("pages/kosarica.html", "kosarica", "Košarica")}
            ${povezavaMenija("pages/stara-narocila.html", "moja_narocila", "Moja naročila")}
        </ul>
    </div>
</div>
<div class="esport-noga-dno">
    <p class="esport-sirina">&copy; ESport 2026 (Beno,Liza,Marko)</p>
</div>`;

// V meniju označi stran ali kategorijo, ki je odprta. Kliče jo tudi seznam izdelkov, ko zamenja kategorijo.
function oznaciMeni() {
    const kategorija = new URLSearchParams(window.location.search).get("kategorija");
    glavaStrani.querySelectorAll(".esport-navigacija a").forEach(povezava => {
        const naslov = new URL(povezava.href);
        if (naslov.pathname === window.location.pathname
                && naslov.searchParams.get("kategorija") === kategorija) {
            povezava.setAttribute("aria-current", "page");
        } else {
            povezava.removeAttribute("aria-current");
        }
    });
}
oznaciMeni();

// Povezave na prijavo se vrnejo na stran, ki je odprta ob kliku (iskanje na seznamu spreminja naslov strani)
glavaStrani.querySelectorAll("[data-prijava]").forEach(povezava => {
    const nastaviCilj = () => { povezava.href = naslovPrijave(povezava.dataset.prijava); };
    document.addEventListener("DOMContentLoaded", nastaviCilj);
    povezava.addEventListener("click", nastaviCilj);
});

// Gumb, ki odpre in zapre del glave. Zapreta ga tudi tipka Escape in klik drugam.
// Vrne funkcijo, s katero ga lahko odpre ali zapre druga koda. Ob vsakem odprtju in zaprtju pokliče obPreklopu.
function spustniMeni(gumb, vsebina, obPreklopu = () => {}) {
    function nastavi(odprt) {
        obPreklopu();
        vsebina.hidden = !odprt;
        gumb.setAttribute("aria-expanded", String(odprt));
    }

    gumb.addEventListener("click", function (dogodek) {
        // Košarica je povezava, zato jo je mogoče odpreti tudi v novem zavihku
        if (dogodek.ctrlKey || dogodek.metaKey || dogodek.shiftKey) {
            return;
        }
        dogodek.preventDefault();
        nastavi(vsebina.hidden);
    });
    document.addEventListener("click", function (dogodek) {
        const pot = dogodek.composedPath();
        if (!vsebina.hidden && !pot.includes(vsebina) && !pot.includes(gumb)) {
            nastavi(false);
        }
    });
    document.addEventListener("keydown", function (dogodek) {
        if (dogodek.key === "Escape" && !vsebina.hidden) {
            nastavi(false);
            gumb.focus();
        }
    });
    return nastavi;
}

spustniMeni(document.getElementById("glava-meni"), document.getElementById("glava-navigacija"));
spustniMeni(document.getElementById("glava-racun"), document.getElementById("meni-racuna"));

document.getElementById("glava-odjava").addEventListener("click", async function () {
    try {
        await apiZahteva("/auth/logout/", { metoda: "POST" });
    } catch (napaka) {
        // 403 pomeni, da je seja že potekla
        if (napaka.status !== 403) {
            throw napaka;
        }
    }
    window.location.reload();
});

// Prijavljenemu uporabniku v meniju računa pokažemo profil, naročila in odjavo
document.addEventListener("DOMContentLoaded", async function () {
    const uporabnik = await trenutniUporabnik();
    glavaStrani.querySelector("[data-seja='gost']").hidden = Boolean(uporabnik);
    glavaStrani.querySelector("[data-seja='uporabnik']").hidden = !uporabnik;
    if (uporabnik) {
        document.getElementById("glava-uporabnik").textContent = uporabnik.email;
    }
});
