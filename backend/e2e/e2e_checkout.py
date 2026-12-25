import re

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


class BlagajnaTests(BrskalnikTestCase):
    def setUp(self):
        super().setUp()
        self.user = User.objects.get(username='demo@esport.si')

    def dodaj_v_kosarico(self, user, ime, kolicina):
        CartItem.objects.create(user=user, product=Product.objects.get(name=ime), quantity=kolicina)

    def placaj(self, kartica):
        self.stran.get_by_label('Številka kartice').fill(kartica)
        self.stran.get_by_label('Velja do (MM/LL)').fill('12/99')
        self.stran.get_by_label('CVC').fill('123')
        self.stran.get_by_role('button', name='Plačaj').click()

    def oddaj_narocilo(self):
        """Odda naročilo na blagajni in vrne njegovo številko z odprte strani naročila."""
        self.stran.get_by_role('button', name='Oddaj naročilo').click()
        expect(self.stran).to_have_url(re.compile(r'/pages/narocilo\.html\?id=\d+$'))
        return self.stran.url.split('=')[1]

    def test_nakup_s_kartico_od_kosarice_do_seznama_narocil(self):
        self.dodaj_v_kosarico(self.user, ZOGA, 2)
        self.dodaj_v_kosarico(self.user, PODLOGA, 1)
        self.prijavi()
        self.stran.goto('/pages/kosarica.html')
        self.stran.get_by_role('link', name='Na blagajno').click()

        for oznaka, vrednost in {'Ime in priimek': 'Ana Novak', 'Naslov': 'Ljubljanska cesta 15',
                                 'Poštna številka': '8000', 'Kraj': 'Novo mesto', 'Država': 'Slovenija'}.items():
            expect(self.stran.get_by_label(oznaka, exact=True)).to_have_value(vrednost)
        self.stran.get_by_label('Kartica').check()
        stevilka = self.oddaj_narocilo()

        expect(self.stran.get_by_text('Čaka na plačilo')).to_be_visible()
        self.placaj('4242 4242 4242 4242')
        expect(self.stran.get_by_text('Plačano', exact=True)).to_be_visible()
        expect(self.stran.get_by_role('listitem').filter(has_text=ZOGA)).to_contain_text('49,98 €')
        expect(self.stran.get_by_role('listitem').filter(has_text=PODLOGA)).to_contain_text('24,99 €')
        expect(self.stran.locator('#narocilo-skupaj')).to_have_text('74,97 €')

        meni = self.stran.locator('.marko-menu')
        expect(meni.get_by_role('link', name='Košarica', exact=True)).to_be_visible()
        meni.get_by_role('button', name='Račun').click()
        meni.get_by_role('link', name='Moja naročila').click()
        povezava = self.stran.get_by_role('link', name=f'Naročilo št. {stevilka}', exact=True)
        vrstica = self.stran.get_by_role('listitem').filter(has=povezava)
        expect(vrstica).to_contain_text('Plačano')
        expect(vrstica).to_contain_text('74,97 €')

    def test_zavrnjena_kartica_in_nov_poskus(self):
        self.dodaj_v_kosarico(self.user, ZOGA, 1)
        narocilo = place_order(self.user, NASLOV, Order.PaymentMethod.CARD)
        self.prijavi()
        self.stran.goto(f'/pages/narocilo.html?id={narocilo.pk}')
        self.placaj('4000 0000 0000 0002')
        expect(self.stran.get_by_text('Kartica je bila zavrnjena.')).to_be_visible()
        expect(self.stran.get_by_text('Testno plačilo – ne vnašajte prave kartice')).to_be_visible()
        expect(self.stran.get_by_label('Številka kartice')).to_have_value('')
        expect(self.stran.get_by_label('CVC')).to_have_value('')

        self.placaj('4242 4242 4242 4242')
        expect(self.stran.get_by_text('Plačano', exact=True)).to_be_visible()
        expect(self.stran.get_by_role('button', name='Plačaj')).to_be_hidden()

    def test_placilo_ob_dostavi_in_preklic(self):
        self.dodaj_v_kosarico(self.user, ZOGA, 1)
        self.prijavi()
        self.stran.goto('/pages/blagajna.html')
        self.stran.get_by_label('Plačilo ob dostavi').check()
        self.oddaj_narocilo()
        expect(self.stran.get_by_text('Plačilo ob dostavi')).to_be_visible()
        expect(self.stran.get_by_label('Številka kartice')).to_be_hidden()

        vprasanja = []

        def potrdi(okno):
            vprasanja.append(okno.message)
            okno.accept()

        self.stran.on('dialog', potrdi)
        preklici = self.stran.get_by_role('button', name='Prekliči naročilo')
        preklici.click()
        expect(self.stran.locator('#narocilo-status')).to_have_text('Preklicano')
        expect(preklici).to_be_hidden()
        self.assertEqual(vprasanja, ['Ali res želite preklicati naročilo?'])

    def test_gost_gre_z_mojih_narocil_na_prijavo(self):
        self.stran.goto('/pages/stara-narocila.html')
        self.pricakuj_naslov('/pages/prijava.html?naprej=stara-narocila.html')

    def test_tuje_narocilo_in_manjkajoca_stevilka(self):
        bob = User.objects.create_user('bob', 'bob@example.com', 'Skrivno-Geslo-2026')
        self.dodaj_v_kosarico(bob, ZOGA, 1)
        tuje = place_order(bob, NASLOV, Order.PaymentMethod.CARD)
        self.prijavi()
        for naslov in (f'/pages/narocilo.html?id={tuje.pk}', '/pages/narocilo.html'):
            with self.subTest(naslov=naslov):
                self.stran.goto(naslov)
                expect(self.stran.get_by_text('Naročilo ni bilo najdeno')).to_be_visible()

    def test_blagajna_ni_dosegljiva_ko_izdelka_ni_vec_na_zalogi(self):
        self.dodaj_v_kosarico(self.user, ZOGA, 2)
        Product.objects.filter(name=ZOGA).update(stock=1)
        self.prijavi()
        self.stran.goto('/pages/kosarica.html')
        vsebina = self.stran.locator('main')
        expect(vsebina.get_by_text('Ni na zalogi')).to_be_visible()
        povezava = vsebina.get_by_text('Na blagajno')
        expect(povezava).to_have_attribute('aria-disabled', 'true')
        self.assertIsNone(povezava.get_attribute('href'))

    def test_blagajna_po_gumbu_nazaj_pokaze_trenutno_kosarico(self):
        self.dodaj_v_kosarico(self.user, ZOGA, 1)
        self.prijavi()
        self.stran.goto('/pages/blagajna.html')
        skupaj = self.stran.locator('#blagajna-skupaj')
        expect(skupaj).to_have_text('24,99 €')

        CartItem.objects.filter(user=self.user).update(quantity=5)
        # Brskalnik v preizkusih strani ne hrani v predpomnilniku za gumb Nazaj, zato njegov dogodek sprožimo sami.
        self.stran.evaluate('window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }))')
        expect(skupaj).to_have_text('124,95 €')
