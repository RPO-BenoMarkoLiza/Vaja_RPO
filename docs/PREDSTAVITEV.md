# ESport – scenarij predstavitve

Predstavitev traja pet minut. Pokaže nakup od iskanja izdelka do odpreme naročila.
Ekipa pred predstavitvijo vpiše, kdo predstavi posamezni del.

| Del | Čas | Trajanje | Predstavi |
| --- | --- | :---: | --- |
| 1. Začetna stran | 0:00–0:25 | 25 s | |
| 2. Iskanje, izdelek in prijava | 0:25–1:10 | 45 s | |
| 3. Košarica in blagajna | 1:10–1:40 | 30 s | |
| 4. Zavrnjena kartica in plačilo | 1:40–2:25 | 45 s | |
| 5. Obdelava naročila v administraciji | 2:25–3:05 | 40 s | |
| 6. Časovnica za kupca | 3:05–3:30 | 25 s | |
| 7. Ocena in mnenje | 3:30–4:00 | 30 s | |
| 8. Jezik in tema | 4:00–4:30 | 30 s | |
| 9. Zaključek | 4:30–5:00 | 30 s | |

Časi so načrt. Ekipa naj scenarij vsaj enkrat preizkusi s štoparico.

## Podatki, ki jih potrebujemo

| Kaj | Podatek |
| --- | --- |
| Kupec | `demo@esport.si` / `DemoEsport2026!` |
| Zaposleni | `admin@esport.si` / `AdminEsport2026!` |
| Kartica, ki je zavrnjena | `4000 0000 0000 0002` |
| Kartica, ki uspe | `4242 4242 4242 4242` |
| Velja do / CVC | `12/30` / `123` |

Plačilo je simulirano. Nikoli ne vnesemo prave kartice. Gesli sta javni, zato sta računa samo za ta računalnik.

## Priprava

Pripravo naredimo vsaj 10 minut pred začetkom.

1. **Nova baza.** Ustavimo strežnik s **Ctrl + C**. Če datoteka `backend/db.sqlite3` že obstaja, jo **preimenujemo in obdržimo**.
   Ne izbrišemo je. V mapi `backend` z aktivnim okoljem `.venv` zaženemo:

   ```bash
   mkdir .local                                  # samo prvič
   mv db.sqlite3 .local/db-pred-predstavitvijo.sqlite3
   python manage.py migrate
   python manage.py seed_demo --users
   python manage.py runserver
   ```

   Ob vsaki ponovitvi izberemo novo ime, da ne prepišemo starejše kopije.
2. **Preverimo izpis.** Zadnja vrstica ukaza `seed_demo` mora biti `Created 4 demo orders for demo@esport.si.`
   Če piše `Demo orders skipped`, baza ni nova. Testna naročila nastanejo samo, če kupec nima naročil in ima prazno košarico.
3. **Okno A – kupec.** Odpremo običajno okno brskalnika na <http://localhost:8000/>. Jezik je *Slovenščina*, tema *Običajna*.
   Kupec **ni** prijavljen.
4. **Okno B – zaposleni.** Odpremo **zasebno okno** brskalnika. Najprej odpremo <http://localhost:8000/>, da se nastavi slovenščina.
   Nato odpremo <http://localhost:8000/admin/>, se prijavimo kot zaposleni in v razdelku *Orders* kliknemo *Orders*.
   Na seznamu so štiri naročila.
   Zasebno okno je potrebno, ker bi prijava zaposlenega v istem oknu odjavila kupca.
5. **Povečava.** Besedilo povečamo s **Ctrl + +**, da se vidi tudi iz zadnje vrste.
6. **Številki kartic** odpremo v beležki, da ju lahko prilepimo.

Vsaka vaja ustvari novo naročilo in mnenje. Pred pravo predstavitvijo zato ponovimo korake 1–4.

## Scenarij

### 1. Začetna stran (0:00–0:25), okno A

**Kliknemo:** pokažemo začetno stran. Pomaknemo se do kategorij in razdelka *Najbolje ocenjeno*, nato nazaj na vrh.

**Povemo:** »ESport je spletna trgovina s športno opremo. Ima šest kategorij, 18 izdelkov in tri poslovalnice.
Zaledni del je narejen v Djangu, stran pa v HTML, CSS in JavaScriptu brez ogrodij.«

### 2. Iskanje, izdelek in prijava (0:25–1:10), okno A

**Kliknemo:**

1. V iskalno polje v glavi vpišemo `zoga` in pritisnemo **Enter**. Seznam pokaže dva izdelka.
2. Kliknemo **Košarkarska žoga Street**.
3. Kliknemo **Dodaj v košarico**. Odpre se stran *Prijava*.
4. Vpišemo e-pošto in geslo kupca ter kliknemo **Prijava**. Vrnemo se na isti izdelek.
5. Še enkrat kliknemo **Dodaj v košarico**. Odpre se spustna košarica s sporočilom *Izdelek je dodan v košarico.*

**Povemo:** »Iskanje najde žogo tudi brez strešice. Za nakup se mora kupec prijaviti, trgovina pa ga nato vrne na izdelek, ki ga je gledal.«

### 3. Košarica in blagajna (1:10–1:40), okno A

**Kliknemo:**

1. V spustni košarici kliknemo **+**. Količina je 2, skupaj 55,98 €.
2. Kliknemo **Na blagajno**. Naslov je že vpisan, izbrana je *Kartica*.
3. Kliknemo **Oddaj naročilo**. Odpre se *Naročilo št. 5* s stanjem plačila *Čaka na plačilo*.

**Povemo:** »Ceno in skupni znesek vedno izračuna strežnik. Naslov pride iz profila. Ob oddaji se zaloga zmanjša.«

### 4. Zavrnjena kartica in plačilo (1:40–2:25), okno A

**Kliknemo:**

1. Vpišemo kartico `4000 0000 0000 0002`, datum `12/30` in CVC `123`. Kliknemo **Plačaj**.
   Izpiše se *Kartica je bila zavrnjena.*
2. Vpišemo kartico `4242 4242 4242 4242` z istim datumom in CVC. Kliknemo **Plačaj**.
   Izpiše se *Plačilo je uspelo.* Stanje plačila je *Plačano*.
3. Pomaknemo se do razdelka *Plačila*. Vidimo zavrnjen in uspešen poskus.

**Povemo:** »Plačilo je simulirano. Zavrnjena kartica naročila ne uniči, kupec poskusi znova. Shranimo samo zadnje štiri števke kartice.«

### 5. Obdelava naročila v administraciji (2:25–3:05), okno B

**Kliknemo:**

1. Osvežimo seznam s **F5**. Na vrhu je novo naročilo 5.
2. Označimo naročili **5** in **4**. Pod *Dejanje* izberemo **Označi kot v obdelavi** in kliknemo **Run**.
   Naročilo 5 se posodobi. Za naročilo 4 se izpiše *To naročilo še ni plačano.*
3. Označimo naročilo **5**, izberemo **Označi kot poslano** in kliknemo **Run**.

**Povemo:** »Zaposleni vodi naročilo korak za korakom. Neplačanega naročila s kartico ne more poslati, druga izbrana naročila pa se vseeno obdelajo.«

### 6. Časovnica za kupca (3:05–3:30), okno A

**Kliknemo:**

1. Osvežimo naročilo s **F5**. Časovnica pokaže *Oddano*, *V obdelavi* in *Odposlano* s časom, *Dostavljeno* pa še sledi.
2. Kliknemo **Račun** in nato **Moja naročila**. Na seznamu je pet naročil v različnih stanjih.

**Povemo:** »Kupec vidi vsak korak s časom. Ko trgovina začne obdelovati naročilo, ga kupec ne more več preklicati.«

### 7. Ocena in mnenje (3:30–4:00), okno A

**Kliknemo:**

1. V iskalno polje vpišemo `street`, pritisnemo **Enter** in kliknemo **Košarkarska žoga Street**.
2. Pomaknemo se do razdelka *Ocene in mnenja*. Izberemo pet zvezdic in vpišemo: `Dober odboj, primerna tudi za asfalt.`
3. Kliknemo **Oddaj mnenje**. Mnenje se prikaže na seznamu.

**Povemo:** »Prijavljen kupec odda eno oceno za vsak izdelek. Povprečna ocena se spremeni takoj.«

### 8. Jezik in tema (4:00–4:30), okno A

**Kliknemo:**

1. Pomaknemo se na vrh. Pri *Jezik* izberemo **English**. Prevedejo se meni, gumbi in ime izdelka.
2. Pri *Theme* izberemo **High contrast**.
3. Vrnemo temo **Default** in jezik **Slovenščina**.

**Povemo:** »Trgovina deluje v treh jezikih in treh barvnih temah. Izbira velja na vseh straneh in ostane shranjena v brskalniku.«

### 9. Zaključek (4:30–5:00), okno B

**Kliknemo:** odpremo <http://localhost:8000/api/docs/> in se pomaknemo do razdelka *orders*.

**Povemo:** »Stran uporablja REST API z 22 potmi. Kodo preverja 76 testov zalednega dela in 41 testov v brskalniku.
Hvala za pozornost, veseli bomo vprašanj.«

## Če kaj odpove

| Težava | Kaj naredimo |
| --- | --- |
| Strežnik se ustavi. | V terminalu znova zaženemo `python manage.py runserver` in osvežimo stran. Naročila ostanejo v bazi. |
| Vrata 8000 so zasedena. | Zaženemo `python manage.py runserver 8001` in v obeh oknih uporabimo naslov `http://localhost:8001/`. |
| Kupec je nenadoma odjavljen. | Zaposleni se je prijavil v istem oknu. Administracijo odpremo v zasebnem oknu, kupca prijavimo znova. |
| Prijava kupca ne uspe. | Preverimo veliki črki in klicaj v geslu. V sili kliknemo *Račun → Registracija*, na blagajni pa naslov vpišemo sami. |
| Kartica ni sprejeta. | Preverimo številko in datum. Trgovina sprejme samo testne kartice, datum mora biti v prihodnosti. |
| Naročilo ima drugo številko. | Baza ni nova. V administraciji označimo zadnje naročilo, vse drugo ostane enako. |
| *Ta izdelek ste že ocenili.* | Mnenje je ostalo od vaje. Izberemo drug izdelek, na primer *Kolesarske rokavice*. |
| Administracija je v angleščini. | V istem oknu odpremo začetno stran trgovine in nato osvežimo administracijo. |
| Ni interneta. | Trgovina in administracija delujeta brez interneta. Izpustimo Swagger in zemljevid poslovalnic. Namesto Swaggerja pokažemo `docs/slike/swagger_novo.jpg`. |
| Zmanjkuje časa. | Najprej izpustimo del 7, nato del 8. |
| Računalnik ne deluje. | Pokažemo [posnetke zaslona v glavnem README](../README.md#posnetki-zaslona) na GitHubu in povemo isto besedilo. |

## Po predstavitvi

Če želimo prejšnjo bazo nazaj, ustavimo strežnik. Bazo s predstavitve premaknemo v `.local` pod novim imenom,
shranjeno kopijo pa premaknemo nazaj:

```bash
mv db.sqlite3 .local/db-predstavitev.sqlite3
mv .local/db-pred-predstavitvijo.sqlite3 db.sqlite3
python manage.py migrate
```
