from playwright.sync_api import expect

from apps.accounts.models import User
from apps.cart.models import CartItem
from apps.catalog.models import Product
from apps.orders.models import Order
from apps.orders.services import place_order

from .base import BrskalnikTestCase

ZOGA = 'Nogometna žoga Pro'
PODLOGA = 'Podloga za jogo'
NASLOV = {'full_name': 'Ana Novak', 'address': 'Ljubljanska cesta 15',
          'city': 'Novo mesto', 'postal_code': '8000', 'country': 'Slovenija'}


class TrgovinaTests(BrskalnikTestCase):
    def setUp(self):
        super().setUp()
        self.user = User.objects.get(username='demo@esport.si')
        self.gumb = self.stran.locator('#glava-kosarica')
        self.znacka = self.stran.locator('#glava-kosarica-znacka')
        self.spustna = self.stran.get_by_role('region', name='Košarica')

    def v_kosarici(self, **kolicine):
        for ime, kolicina in kolicine.items():
            CartItem.objects.create(user=self.user, product=Product.objects.get(name={'ZOGA': ZOGA, 'PODLOGA': PODLOGA}[ime]), quantity=kolicina)

    def kartica(self, ime):
        return self.stran.get_by_role('article').filter(has_text=ime)

    def znesek(self, ime, kolicina):
        """Znesek vrstice, kot ga izpiše stran, npr. '1074,00 €'"""
        return f'{Product.objects.get(name=ime).price * kolicina:.2f} €'.replace('.', ',')

    def imena(self):
        return self.stran.locator('#izdelki-seznam h3')

    def test_dodajanje_in_urejanje_v_spustni_kosarici(self):
        self.prijavi()
        self.stran.goto('/pages/izdelki.html')
        # Oznaka izgine, če bi se stran ponovno naložila
        self.stran.evaluate('window.istaStran = true')
        self.kartica(ZOGA).get_by_role('button', name='Dodaj v košarico').click()
        vrstica = self.spustna.get_by_role('listitem').filter(has_text=ZOGA)
        expect(vrstica).to_be_visible()
        expect(self.znacka).to_have_text('1')
        expect(vrstica.get_by_role('button', name='Zmanjšaj količino')).to_be_disabled()

        vrstica.get_by_role('button', name='Povečaj količino').click()
        expect(self.znacka).to_have_text('2')
        expect(vrstica.get_by_label('Količina')).to_have_value('2')
        expect(vrstica.locator('.marko-cena')).to_have_text('49,98 €')
        expect(self.spustna.locator('.esport-vsota')).to_contain_text('49,98 €')

        vrstica.get_by_role('button', name='Odstrani').click()
        expect(self.spustna.get_by_text('Vaša košarica je prazna.')).to_be_visible()
        expect(self.znacka).to_be_hidden()
        self.assertTrue(self.stran.evaluate('window.istaStran'))

    def test_spustna_kosarica_in_stran_kosarice_kazeta_isto(self):
        self.v_kosarici(ZOGA=1)
        self.prijavi()
        self.stran.goto('/pages/kosarica.html')
        na_strani = self.stran.locator('main').get_by_role('listitem').filter(has_text=ZOGA)
        v_spustni = self.spustna.get_by_role('listitem').filter(has_text=ZOGA)
        expect(na_strani).to_be_visible()
        self.gumb.click()
        v_spustni.get_by_role('button', name='Povečaj količino').click()
        expect(na_strani.get_by_label('Količina')).to_have_value('2')
        expect(self.stran.locator('#kosarica-skupaj')).to_have_text('49,98 €')

        # Klik na stran bi spustno košarico zaprl, zato količino spremenimo s tipkovnico
        polje = na_strani.get_by_label('Količina')
        polje.focus()
        polje.press('ArrowUp')
        polje.press('Enter')
        expect(v_spustni.get_by_label('Količina')).to_have_value('3')
        expect(v_spustni.locator('.marko-cena')).to_have_text('74,97 €')

    def test_kolicina_nad_zalogo_v_spustni_kosarici(self):
        zaloga = Product.objects.get(name=ZOGA).stock
        self.v_kosarici(ZOGA=zaloga)
        self.prijavi()
        self.stran.goto('/')
        self.gumb.click()
        self.spustna.get_by_role('button', name='Povečaj količino').click()
        expect(self.spustna.get_by_text('Za to količino ni dovolj zaloge.')).to_be_visible()
        expect(self.spustna.get_by_label('Količina')).to_have_value(str(zaloga))
        expect(self.znacka).to_have_text(str(zaloga))

    def test_klik_na_odstrani_takoj_po_vnosu_v_spustni_kosarici(self):
        self.v_kosarici(ZOGA=2, PODLOGA=1)
        self.prijavi()
        self.stran.goto('/')
        self.gumb.click()
        polje = self.spustna.get_by_role('listitem').filter(has_text=ZOGA).get_by_label('Količina')
        polje.fill('999')
        # Pritisk miške shrani količino, gumb pa spustimo šele, ko je sporočilo o zalogi že izpisano
        podloga = self.spustna.get_by_role('listitem').filter(has_text=PODLOGA)
        podloga.get_by_role('button', name='Odstrani').hover()
        self.stran.mouse.down()
        expect(self.spustna.get_by_text('Za to količino ni dovolj zaloge.')).to_be_visible()
        self.stran.mouse.up()
        expect(podloga).to_have_count(0)
        expect(self.znacka).to_have_text('2')

    def test_zapiranje_spustne_kosarice_in_prijava_gosta(self):
        self.stran.goto('/pages/izdelki.html?iskanje=žoga')
        expect(self.gumb).to_have_attribute('aria-expanded', 'false')
        self.gumb.click()
        prijava = self.spustna.get_by_role('link', name='Prijava')
        expect(prijava).to_be_visible()
        expect(self.gumb).to_have_attribute('aria-expanded', 'true')

        prijava.focus()
        self.stran.keyboard.press('Escape')
        expect(self.spustna).to_be_hidden()
        expect(self.gumb).to_be_focused()
        expect(self.gumb).to_have_attribute('aria-expanded', 'false')

        self.gumb.click()
        self.stran.get_by_role('heading', name='Vsi izdelki').click()
        expect(self.spustna).to_be_hidden()

        self.gumb.click()
        prijava.click()
        self.stran.fill('#prijava-email', 'demo@esport.si')
        self.stran.fill('#prijava-geslo', 'DemoEsport2026!')
        self.stran.get_by_role('button', name='Prijava').click()
        self.pricakuj_naslov('/pages/izdelki.html?iskanje=%C5%BEoga')

    def test_iskanje_razvrscanje_in_filtri_ostanejo_v_naslovu(self):
        self.stran.goto('/')
        iskanje = self.stran.get_by_role('searchbox')
        iskanje.fill('Žoga')
        iskanje.press('Enter')
        self.pricakuj_naslov('/pages/izdelki.html?iskanje=%C5%BDoga')
        expect(self.imena()).to_have_text(['Košarkarska žoga Street', ZOGA])

        # Enter v glavi na seznamu ohrani kategorijo in razvrstitev
        self.stran.locator('main').get_by_role('button', name='Košarka').click()
        self.stran.get_by_label('Razvrsti').select_option('Cena: najnižja najprej')
        iskanje.fill('kosark')
        iskanje.press('Enter')
        self.stran.reload()
        expect(self.imena()).to_have_text(['Košarkarska žoga Street', 'Košarkarski copati Jump', 'Košarkarski koš Home'])
        expect(iskanje).to_have_value('kosark')
        expect(self.stran.get_by_role('heading', level=1)).to_have_text('Košarka')
        expect(self.stran.get_by_label('Razvrsti')).to_have_value('cena-gor')

        self.stran.goto('/pages/izdelki.html')
        self.stran.get_by_label('Razvrsti').select_option('Cena: najnižja najprej')
        expect(self.imena()).to_have_count(18)
        expect(self.imena().nth(0)).to_have_text('Kolesarske rokavice')

    def test_na_telefonu_se_stran_ne_pomika_vstran(self):
        self.v_kosarici(ZOGA=1)
        narocilo = place_order(self.user, NASLOV, Order.PaymentMethod.CARD)
        self.v_kosarici(ZOGA=1, PODLOGA=1)
        self.prijavi()
        self.stran.set_viewport_size({'width': 390, 'height': 800})
        zoga = Product.objects.get(name=ZOGA)
        for pot, vsebina in {
            '/': '#domov-novo', '/pages/izdelki.html': '#izdelki-seznam article >> nth=0',
            f'/pages/izdelek.html?id={zoga.pk}': '#izdelek-sorodni', '/pages/kosarica.html': '#kosarica-vsebina',
            '/pages/blagajna.html': '#blagajna-obrazec', f'/pages/narocilo.html?id={narocilo.pk}': '#placilo-obrazec',
            '/pages/stara-narocila.html': f'#narocila-seznam li:has-text("Naročilo št. {narocilo.pk}")',
        }.items():
            with self.subTest(pot=pot):
                self.stran.goto(pot)
                expect(self.stran.locator(vsebina)).to_be_visible()
                self.assertEqual(self.stran.evaluate('document.documentElement.scrollWidth'), 390)

        meni = self.stran.get_by_role('navigation', name='Meni')
        expect(meni).to_be_hidden()
        self.stran.get_by_role('button', name='Meni').click()
        meni.get_by_role('link', name='Tek', exact=True).click()
        self.pricakuj_naslov('/pages/izdelki.html?kategorija=tek')

    def test_napaka_streznika_pri_dodajanju_ima_prevedeno_sporocilo(self):
        self.prijavi()
        zahteve = []
        self.stran.route('**/api/cart/items/', zahteve.append)
        self.stran.goto('/pages/izdelki.html')
        dodaj = self.kartica(PODLOGA).get_by_role('button', name='Dodaj v košarico')
        dodaj.click()
        # Med zahtevo gumb ni aktiven, zato dvojni klik izdelka ne doda dvakrat
        expect(dodaj).to_be_disabled()
        zahteve[0].fulfill(status=500, content_type='text/html', body='<h1>Server Error (500)</h1>')
        expect(self.stran.get_by_text('Prišlo je do napake. Poskusite znova.')).to_be_visible()
        expect(dodaj).to_be_enabled()

    def test_gumb_plus_ostane_pod_misko_ko_znesek_dobi_novo_stevko(self):
        URA = 'Športna ura Pace'
        self.v_kosarici(ZOGA=4)
        CartItem.objects.create(user=self.user, product=Product.objects.get(name=URA), quantity=5)
        self.prijavi()
        for sirina in (1280, 390):
            with self.subTest(sirina=sirina):
                self.user.cart_items.filter(product__name=ZOGA).update(quantity=4)
                self.user.cart_items.filter(product__name=URA).update(quantity=5)
                self.stran.set_viewport_size({'width': sirina, 'height': 800})
                self.stran.goto('/')
                self.gumb.click()
                # Uporabnik klika na istem mestu: 99,96 € -> 299,88 € in 895,00 € -> 1253,00 €
                for ime, kolicine in ((ZOGA, range(5, 13)), (URA, range(6, 8))):
                    vrstica = self.spustna.get_by_role('listitem').filter(has_text=ime)
                    vec = vrstica.get_by_role('button', name='Povečaj količino')
                    vec.hover()
                    lega = vec.bounding_box()
                    for kolicina in kolicine:
                        self.stran.mouse.down()
                        self.stran.mouse.up()
                        expect(vrstica.get_by_label('Količina')).to_have_value(str(kolicina))
                        expect(vrstica.locator('.marko-cena')).to_have_text(self.znesek(ime, kolicina))
                        self.assertEqual(vec.bounding_box(), lega)

    def test_starejse_branje_ne_prepise_novejse_kolicine(self):
        self.v_kosarici(ZOGA=1)
        self.prijavi()
        self.stran.goto('/')
        self.gumb.click()
        polje = self.spustna.get_by_label('Količina')
        vec = self.spustna.get_by_role('button', name='Povečaj količino')
        expect(polje).to_have_value('1')
        zadrzane = []

        # Prvi klik se shrani, branje košarice pa zadržimo in vmes kliknemo drugič
        self.stran.route('**/api/cart/', zadrzane.append)
        with self.stran.expect_request('**/api/cart/'):
            vec.click()
        vec.click()
        expect(polje).to_have_value('3')

        # Staro branje (2 kosa) se konča, druga sprememba je še na poti, uporabnik klikne tretjič
        self.stran.route('**/api/cart/items/*/', zadrzane.append)
        with self.stran.expect_request('**/api/cart/items/*/'):
            zadrzane.pop().continue_()
        vec.click()
        expect(polje).to_have_value('4')

        # Od tu naprej zahtev ne zadržujemo več
        self.stran.route('**/api/cart/**', lambda zahteva: zahteva.continue_())
        zadrzane.pop().continue_()
        expect(self.znacka).to_have_text('4')
        expect(polje).to_have_value('4')

    def test_velika_znacka_na_telefonu_ne_razsiri_strani(self):
        self.v_kosarici(ZOGA=1)
        self.prijavi()
        self.stran.set_viewport_size({'width': 390, 'height': 800})
        for kosov in (12, 120):
            with self.subTest(kosov=kosov):
                self.user.cart_items.update(quantity=kosov)
                self.stran.goto('/')
                expect(self.znacka).to_have_text(str(kosov))
                self.assertEqual(self.stran.evaluate('document.documentElement.scrollWidth'), 390)

    def test_spustna_kosarica_na_nizkem_zaslonu_pokaze_celo_vrstico(self):
        self.v_kosarici(ZOGA=1, PODLOGA=1)
        self.prijavi()
        self.stran.set_viewport_size({'width': 740, 'height': 360})
        self.stran.goto('/')
        self.gumb.click()
        vrstica = self.spustna.get_by_role('listitem').filter(has_text=ZOGA)
        expect(vrstica).to_be_in_viewport(ratio=1)

    def test_dvojni_klik_na_odstrani_ne_pokaze_napake(self):
        self.v_kosarici(ZOGA=1, PODLOGA=1)
        self.prijavi()
        self.stran.goto('/')
        self.gumb.click()
        zoga = self.spustna.get_by_role('listitem').filter(has_text=ZOGA)
        zoga.get_by_role('button', name='Odstrani').dblclick()
        expect(zoga).to_have_count(0)
        expect(self.znacka).to_have_text('1')
        expect(self.stran.locator('#spustna-sporocilo')).to_be_empty()

    def test_pocasen_dvojni_klik_na_odstrani_ne_odstrani_naslednje_vrstice(self):
        self.v_kosarici(ZOGA=1, PODLOGA=1)
        self.prijavi()
        # Tu sta imeni v eni vrstici, zato sta vrstici košarice enako visoki
        self.stran.set_viewport_size({'width': 740, 'height': 800})
        self.stran.goto('/')
        self.gumb.click()
        vrstice = self.spustna.get_by_role('listitem')
        prva = vrstice.filter(has_text=ZOGA)
        prva.get_by_role('button', name='Odstrani').hover()
        self.stran.mouse.down()
        self.stran.mouse.up()
        # Ko prva vrstica izgine, je pod miško gumb naslednje
        expect(prva).to_have_count(0)
        self.stran.mouse.down(click_count=2)
        self.stran.mouse.up(click_count=2)

        # Spremembe se pošiljajo po vrsti: če bi drugi klik vrstico odstranil, ta ne bi uspela
        vrstice.get_by_role('button', name='Povečaj količino').click()
        expect(self.znacka).to_have_text('2')
        self.assertEqual(self.user.cart_items.get().product.name, PODLOGA)

    def test_prekinjena_povezava_ima_prevedeno_sporocilo_ki_po_zaprtju_izgine(self):
        self.prijavi()
        self.stran.goto('/pages/izdelki.html')
        self.stran.route('**/api/cart/items/', lambda zahteva: zahteva.abort())
        self.kartica(PODLOGA).get_by_role('button', name='Dodaj v košarico').click()
        sporocilo = self.spustna.get_by_text('Prišlo je do napake. Poskusite znova.')
        expect(sporocilo).to_be_visible()
        self.stran.keyboard.press('Escape')
        self.gumb.click()
        expect(self.spustna.get_by_text('Vaša košarica je prazna.')).to_be_visible()
        expect(sporocilo).to_have_count(0)

    def test_odjava_po_poteku_seje_pokaze_glavo_za_gosta(self):
        self.prijavi()
        self.stran.goto('/')
        racun = self.stran.get_by_role('button', name='Račun')
        racun.click()
        odjava = self.stran.get_by_role('button', name='Odjava')
        expect(odjava).to_be_visible()
        self.stran.context.clear_cookies()
        with self.stran.expect_event('load', timeout=5000):
            odjava.click()
        racun.click()
        expect(self.stran.locator('#meni-racuna').get_by_role('link', name='Prijava')).to_be_visible()
