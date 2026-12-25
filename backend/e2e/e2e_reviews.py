import re
from datetime import datetime, timezone

from playwright.sync_api import expect

from apps.accounts.models import User
from apps.cart.models import CartItem
from apps.catalog.models import Product, Review
from apps.orders.models import Order
from apps.orders.services import advance_order, cancel_order, pay_order, place_order

from .base import BrskalnikTestCase

ZOGA = 'Nogometna žoga Pro'
NASLOV = {'full_name': 'Ana Novak', 'address': 'Ljubljanska cesta 15',
          'city': 'Novo mesto', 'postal_code': '8000', 'country': 'Slovenija'}


class PotekNarocilaTests(BrskalnikTestCase):
    def setUp(self):
        super().setUp()
        self.user = User.objects.get(username='demo@esport.si')
        self.koraki = self.stran.locator('#narocilo-potek').get_by_role('listitem')

    def narocilo(self, nacin_placila, *stanja):
        CartItem.objects.create(user=self.user, product=Product.objects.get(name=ZOGA), quantity=1)
        narocilo = place_order(self.user, NASLOV, nacin_placila)
        if nacin_placila == Order.PaymentMethod.CARD:
            pay_order(narocilo, '4242424242424242')
        for stanje in stanja:
            advance_order(narocilo, stanje, self.user)
        return narocilo

    def odpri(self, narocilo):
        # Vsak korak dobi svoj dan: 1., 2., 3. in 4. marec 2026
        for dan, dogodek in enumerate(narocilo.history.all(), start=1):
            dogodek.created_at = datetime(2026, 3, dan, 12, tzinfo=timezone.utc)
            dogodek.save()
        self.prijavi()
        self.stran.goto(f'/pages/narocilo.html?id={narocilo.pk}')

    def test_odposlano_narocilo_ima_tri_dosezene_korake(self):
        self.odpri(self.narocilo(Order.PaymentMethod.CARD, Order.Status.PROCESSING, Order.Status.SHIPPED))
        expect(self.koraki).to_have_text([
            re.compile(r'^\s*Oddano\s*1\. mar\. 2026, \d+:\d\d\s*$'),
            re.compile(r'^\s*V obdelavi\s*2\. mar\. 2026, \d+:\d\d\s*$'),
            re.compile(r'^\s*Odposlano\s*3\. mar\. 2026, \d+:\d\d\s*$'),
            re.compile(r'^\s*Dostavljeno\s*Sledi\s*$'),
        ])
        expect(self.koraki.and_(self.stran.locator('[aria-current="step"]'))).to_contain_text(['Odposlano'])

    def test_preklicano_narocilo_nima_prihodnjih_korakov(self):
        narocilo = self.narocilo(Order.PaymentMethod.CARD, Order.Status.PROCESSING)
        cancel_order(narocilo, staff_user=self.user)
        self.odpri(narocilo)
        expect(self.koraki).to_have_text([
            re.compile('Oddano.*1. mar. 2026'), re.compile('V obdelavi.*2. mar. 2026'),
            re.compile('Preklicano.*3. mar. 2026'),
        ])

    def test_dostavljeno_narocilo_je_placano_ob_dostavi(self):
        self.odpri(self.narocilo(Order.PaymentMethod.CASH_ON_DELIVERY, Order.Status.PROCESSING,
                                 Order.Status.SHIPPED, Order.Status.DELIVERED))
        expect(self.stran.locator('#narocilo-status')).to_have_text('Dostavljeno')
        placilo = self.stran.locator('#narocilo-placila').get_by_role('listitem')
        expect(placilo).to_contain_text('Plačano ob dostavi')
        expect(placilo).not_to_contain_text('••••')


class MnenjaTests(BrskalnikTestCase):
    def setUp(self):
        super().setUp()
        # Demo uporabnik je žogo že ocenil s 5, zato mnenja pišemo z novim uporabnikom.
        User.objects.create_user('ana', 'ana@example.com', 'Skrivno-Geslo-2026')
        self.naslov = f'/pages/izdelek.html?id={Product.objects.get(name=ZOGA).pk}'
        self.razdelek = self.stran.locator('#mnenja')
        self.mnenja = self.razdelek.get_by_role('listitem')
        self.komentar = self.razdelek.get_by_label('Komentar')
        self.oddaj = self.razdelek.get_by_role('button', name='Oddaj mnenje')

    def test_oddano_mnenje_je_prvo_in_povprecje_se_osvezi(self):
        self.prijavi('ana')
        self.stran.goto(self.naslov)
        ocena = self.stran.locator('#izdelek-ocena')
        expect(ocena).to_contain_text('5 / 5 (1)')
        # Oznaka izgine, če bi se stran ponovno naložila
        self.stran.evaluate('window.istaStran = true')
        self.razdelek.get_by_role('radio', name='1 / 5').focus()
        for _ in range(3):
            self.stran.keyboard.press('ArrowRight')
        expect(self.razdelek.get_by_role('radio', name='4 / 5')).to_be_checked()
        self.komentar.fill('Dobra žoga za igrišče.')
        self.oddaj.click()

        expect(self.mnenja).to_contain_text(['Dobra žoga za igrišče.', 'Odlična žoga'])
        expect(self.mnenja.nth(0).get_by_role('img', name='4 / 5')).to_be_visible()
        expect(ocena).to_contain_text('4.5 / 5 (2)')
        expect(self.oddaj).to_be_hidden()
        self.assertTrue(self.stran.evaluate('window.istaStran'))

    def test_gost_vidi_povezavo_na_prijavo_brez_obrazca(self):
        self.stran.goto(self.naslov)
        prijava = self.razdelek.get_by_role('link', name='Prijava')
        expect(prijava).to_be_visible()
        expect(self.oddaj).to_be_hidden()
        prijava.click()
        self.pricakuj_naslov('/pages/prijava.html?naprej=' + self.naslov.split('/')[-1]
                             .replace('?', '%3F').replace('=', '%3D'))

    def test_komentar_s_kodo_html_je_izpisan_kot_besedilo(self):
        koda = '<img src=x onerror="window.vdor = true">'
        self.prijavi('ana')
        self.stran.goto(self.naslov)
        self.razdelek.get_by_role('radio', name='1 / 5').check()
        self.komentar.fill(koda)
        self.oddaj.click()
        expect(self.mnenja.nth(0)).to_contain_text(koda)
        expect(self.razdelek.locator('img')).to_have_count(0)
        self.assertEqual(Review.objects.get(user__username='ana').comment, koda)
        self.assertFalse(self.stran.evaluate('Boolean(window.vdor)'))

    def test_zavrnjeno_mnenje_in_zamenjava_jezika(self):
        self.prijavi()
        self.stran.goto(self.naslov)
        self.razdelek.get_by_role('radio', name='2 / 5').check()
        self.komentar.fill('Drugo mnenje')

        # Napaka polja in zamenjava jezika obrazec ohranita, odgovor "že ocenjeno" pa ga zamenja
        self.stran.route('**/reviews/', lambda pot: pot.fulfill(status=400, json={'comment': ['Predolgo.']}), times=1)
        self.oddaj.click()
        expect(self.razdelek.get_by_text('Predolgo.')).to_be_visible()
        self.stran.locator('#izbira-jezika').select_option('en')
        expect(self.stran.get_by_role('heading', level=1)).to_have_text('Pro football')
        expect(self.razdelek.get_by_role('radio', name='2 / 5')).to_be_checked()
        expect(self.razdelek.get_by_label('Comment')).to_have_value('Drugo mnenje')

        oddaj = self.razdelek.get_by_role('button', name='Post review')
        oddaj.click()
        expect(self.razdelek.get_by_text('You have already reviewed this product.')).to_be_visible()
        expect(oddaj).to_be_hidden()
