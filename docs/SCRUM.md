# ESport – spremljanje razvoja po Scrumu

Pregled vseh razvojnih ciklov: cilj, naloge, nosilci, stanje in rezultat. Dokument je osnova za predstavitev projekta.
Podrobna poročila za 2. in 3. cikel so v [POROCILA.md](POROCILA.md).

## Ekipa

| Član | Področje |
| --- | --- |
| **Beno Zupanc** | backend, podatkovna baza, REST API, integracija |
| **Marko Hlačar** | frontend – trgovina, meni, jeziki, teme |
| **Elisabeth (Liza) Sambolec** | frontend – uporabniški računi, košarica, naročila |

## Kako vodimo dokument

- **Nosilec** je član, ki je odgovoren za nalogo: pozna rešitev, jo preveri in jo predstavi.
- **Pregledal/-a** izpiše član, ki je nalogo res preizkusil. Polje ostane prazno, dokler pregleda ni.
- **Stanje:** `Načrtovano` → `V delu` → `V pregledu` → `Končano`. `V pregledu` pomeni, da naloga deluje in testi uspejo, čaka pa na pregled člana in združitev v `main`. Prenesena naloga dobi oznako `Prenos`.
- **Točke** v ciklih 4–6 so predlog. Ekipa jih potrdi s Planning Pokrom.
- Naloga je končana, ko deluje v brskalniku, testi uspejo in je koda združena v `main`.

## Pregled ciklov

| Cikel | Obdobje | Cilj | Stanje |
| --- | --- | --- | --- |
| 1 | 12. 11.–21. 11. 2026 | Načrt projekta in razdelitev dela | ✅ Končano |
| 2 | 21. 11.–10. 12. 2026 | Gradniki: API, baza, osnovne strani | ✅ Končano |
| 3 | 10. 12.–21. 12. 2026 | Povezava frontenda z backendom | ✅ Končano, del nalog prenesen |
| 4 | *določi ekipa* | Kupec lahko kupi in plača | 🔍 V pregledu |
| 5 | *določi ekipa* | Naročilu lahko sledimo do dostave, trgovina ima nov videz | 🔍 V pregledu |
| 6 | *določi ekipa* | Trgovina je pripravljena za predstavitev | 🔍 V pregledu |

Obdobja ciklov 1–3 so povzeta po datumih nalog in združitev na GitHubu.

---

## 1. cikel – načrtovanje ✅

**Cilj:** ekipa ve, kaj gradi, s čim in kdo je za kaj odgovoren.

| Naloga | GitHub | Opravil/-a |
| --- | --- | --- |
| Repozitorij in prvi README | #1 | Marko |
| Izbira teme: trgovina s športno opremo | #2 | vsi |
| Časovni okvir, funkcionalnosti, strategija, gradniki | #6, #7, #8, #9 | vsi |
| Tabla GitHub Project | #43 | Marko |
| Komunikacijski kanal in orodje za vodenje dela | #53, #54 | vsi |
| Prvo poročilo | #15 | Liza |
| Posodobitev README | #16, PR #23 | Beno |

**Rezultat:** seznam obveznih in neobveznih funkcionalnosti, razdelitev backend / frontend.

## 2. cikel – gradniki ✅

**Cilj:** vsak del obstaja samostojno.

| Naloga | GitHub | Opravil/-a |
| --- | --- | --- |
| Podatkovna baza: uporabniki, izdelki, naročila | #10, #11, #13 | Beno |
| API: prijava, profil, geslo, katalog, košarica, naročila, jezik | #17, #25, #27, #29, #31, #33, #35, #37 | Beno |
| 42 testov, OpenAPI, navodila za frontend | #39, PR #61, #62 | Beno |
| Glavna stran, meni, prikaz izdelkov in podrobnosti | #20, #26, #52 | Marko |
| Drugo poročilo | #55 | Marko |
| Strani za registracijo, prijavo, pozabljeno geslo, profil | #30, #32, #34, PR #63 | Liza |

**Rezultat:** delujoč API in statične strani s testnimi podatki.

## 3. cikel – integracija ✅

**Cilj:** strani uporabljajo prave podatke iz baze.

| Naloga | GitHub | Opravil/-a |
| --- | --- | --- |
| Nova začetna stran ESport s kategorijami in slikami | PR #65 | Marko |
| Izbira jezika SL / EN / ES | #38 | Marko |
| Tri barvne teme | #64 | Marko |
| Popravek španskega prevoda | #67 | Marko |
| Povezava strani z API-jem, seznam izdelkov, iskanje | PR #66 | Beno |
| API za poslovalnice, ocene in slike | #12, #14, #41, #44, #46 | Beno |
| Testni podatki `seed_demo`, 54 testov | PR #66 | Beno |
| Opis projekta in načrt 3. cikla v dokumentaciji | – | Liza |

**Rezultat:** registracija, prijava, profil, katalog in ocene delujejo v brskalniku.

**Prenos v 4. in 5. cikel zaradi bolezni:** košarica (#28), pregled naročil (#36), obrazec za oceno (#45).

---

## 4. cikel – nakup in plačilo 🔍

**Cilj:** kupec izbere izdelke, odda naročilo in ga plača s testno kartico ali ob dostavi.

| ID | Naloga | GitHub | Nosilec | Točke | Stanje | Pregledal/-a |
| --- | --- | --- | --- | :---: | --- | --- |
| 4.1 | API za plačilo: testne kartice, plačilo ob dostavi, vračilo ob preklicu | nova | Beno | 8 | V pregledu | |
| 4.2 | Stran košarice: količine, odstranjevanje, skupni znesek | #28 | Liza | 5 | V pregledu | |
| 4.3 | Gumb »Dodaj v košarico« in števec v meniju | nova | Marko | 3 | V pregledu | |
| 4.4 | Avtomatski testi v brskalniku | nova | Beno | 3 | V pregledu | |
| 4.5 | Blagajna: naslov, način plačila, obrazec za kartico | nova | Marko | 5 | V pregledu | |
| 4.6 | Moja naročila, podrobnosti in preklic | #36 | Liza | 5 | V pregledu | |

**Predstavitev ob koncu cikla:** nakup dveh izdelkov, zavrnjena kartica, ponovni poskus, plačano naročilo.

**Rezultat:**

- Nov kupec se registrira, napolni košarico, odda naročilo in ga plača.
- Zavrnjena kartica pusti naročilo odprto, kupec lahko poskusi znova.
- Preklic plačanega naročila vrne zalogo in zabeleži vračilo.
- Vsak poskus plačila je shranjen v bazi. Od številke kartice hranimo le zadnje štiri števke.
- 63 testov zalednega dela in 13 testov v brskalniku uspe.

**Napake, najdene in popravljene med pregledom kode:**

- Klik na »Odstrani« takoj po vnosu količine ni odstranil izdelka.
- Po gumbu »Nazaj« v brskalniku je blagajna pokazala star znesek.

**Testne kartice** (poljuben prihodnji datum in tri števke CVC):

| Številka | Izid |
| --- | --- |
| 4242 4242 4242 4242 | plačilo uspe |
| 4000 0000 0000 0002 | kartica je zavrnjena |
| 4000 0000 0000 9995 | na kartici ni dovolj sredstev |

## 5. cikel – sledenje naročilom in prenova videza 🔍

**Cilj:** trgovina obdela naročilo do dostave, kupec pa vidi vsak korak. Trgovina deluje in izgleda kot prava spletna trgovina.

| ID | Naloga | GitHub | Nosilec | Točke | Stanje | Pregledal/-a |
| --- | --- | --- | --- | :---: | --- | --- |
| 5.1 | Stanja naročila in zgodovina sprememb | nova | Beno | 5 | V pregledu | |
| 5.2 | Obdelava naročil v administraciji | nova | Beno | 3 | V pregledu | |
| 5.3 | Časovnica naročila za kupca | nova | Liza | 3 | V pregledu | |
| 5.4 | Obrazec za oceno in mnenje | #45 | Liza | 3 | V pregledu | |
| 5.5 | Stran s poslovalnicami | #42 | Marko | 3 | V pregledu | |
| 5.6 | Enoten meni, prevodi in teme na vseh straneh | #20 | Marko | 5 | V pregledu | |
| 5.7 | Prenova videza: glava, domača stran, kartice izdelkov, noga | nova | Marko | 8 | V pregledu | |
| 5.8 | Spustna košarica z urejanjem količin | nova | Liza | 5 | V pregledu | |
| 5.9 | Iskanje, razvrščanje in filter zaloge | nova | Marko | 3 | V pregledu | |
| 5.10 | Slika za vsak izdelek (prej 6.1) | #18 | Marko | 5 | V pregledu | |
| 5.11 | Španski opisi izdelkov (prej 6.2) | #22 | Marko | 2 | V pregledu | |

**Predstavitev ob koncu cikla:** spustna košarica, naročilo gre skozi obdelavo, odpremo in dostavo, kupec odda oceno.

**Rezultat:**

- Zaposleni v administraciji premika naročilo po korakih, kupec vidi časovnico s časom vsakega koraka.
- Košarico kupec ureja v spustnem meniju na vsaki strani, razen na blagajni.
- Vse strani imajo isto glavo in nogo, tri jezike in tri barvne teme ter delujejo na telefonu.
- Vsak od 18 izdelkov ima svojo ilustracijo in opis v treh jezikih.
- Kupec odda oceno in mnenje, poišče poslovalnico in razvrsti izdelke.
- 71 testov zalednega dela in 41 testov v brskalniku uspe.

**Sprememba načrta:** prenova videza je bila dodana med ciklom. Slike izdelkov in španski opisi so zato prestavljeni iz 6. cikla.

**Napake, najdene in popravljene med pregledom kode:**

- Gumb »+« v košarici se je med hitrim klikanjem premaknil.
- Pri zelo hitrih klikih je starejši odgovor strežnika prepisal novo količino.
- Dvojni klik na »Odstrani« je odstranil dva izdelka.
- Pri 10 ali več kosih se je stran na telefonu pomikala vstran.

## 6. cikel – zaključek in predstavitev 🔍

**Cilj:** trgovino zaženemo po navodilih in jo predstavimo brez priprav.

| ID | Naloga | GitHub | Nosilec | Točke | Stanje | Pregledal/-a |
| --- | --- | --- | --- | :---: | --- | --- |
| 6.3 | Testna naročila v vseh stanjih in varne nastavitve | nova | Beno | 3 | V pregledu | |
| 6.4 | Posodobljena dokumentacija in posnetki zaslona | nova | Beno | 3 | V pregledu | |
| 6.5 | Scenarij predstavitve | nova | Liza | 2 | V pregledu | |

**Predstavitev ob koncu cikla:** celoten nakup po scenariju, v petih minutah.

**Rezultat:**

- Ukaz `seed_demo --users` ustvari kupca, zaposlenega in štiri naročila: oddano, odposlano, dostavljeno in preklicano.
- Brez razvojnega načina aplikacija zahteva svoj skrivni ključ in uporablja varne piškotke.
- Navodila, posnetki zaslona in [scenarij predstavitve](PREDSTAVITEV.md) ustrezajo sedanji trgovini.
- 76 testov zalednega dela in 41 testov v brskalniku uspe.

**Napaka, najdena in popravljena med pregledom kode:** shranjevanje seznama izdelkov v administraciji je lahko povrnilo zalogo, ki so jo kupci medtem že kupili. Zalogo zdaj urejamo na strani posameznega izdelka.

---

## Kazalniki

| Po ciklu | Testi | API-poti | Dokončane točke |
| --- | :---: | :---: | :---: |
| 2 | 42 | – | – |
| 3 | 54 | 21 | – |
| 4 | 63 + 13 v brskalniku | 22 | 0 od 29, vse v pregledu |
| 5 | 71 + 41 v brskalniku | 22 | 0 od 45, vse v pregledu |
| 6 | 76 + 41 v brskalniku | 22 | 0 od 8, vse v pregledu |

## Retrospektive

Vsak član po ciklu doda eno vrstico na vprašanje. Zapišemo samo to, kar je ekipa res povedala.

| Cikel | Kaj je šlo dobro | Kaj izboljšamo | Ukrep |
| --- | --- | --- | --- |
| 4 | | | |
| 5 | | | |
| 6 | | | |

## Ureditev table GitHub

Naloge so na tabli še odprte, čeprav so narejene. Pred zaprtjem jih nosilec preveri.

- **Backend (Beno):** #14, #19, #21, #24 (podvojena #21), #27, #29, #31, #33, #35, #37, #41, #44, #46
- **Frontend (Marko):** #22, #26
- **Prevod:** #67, popravljen v `es.json`; ime kategorije v `seed_demo.py` je popravljeno v nalogi 5.11
- **Testni vnosi za brisanje:** #3, #4
