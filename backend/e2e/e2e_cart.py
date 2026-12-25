from decimal import Decimal

from playwright.sync_api import expect

from apps.accounts.models import User
from apps.cart.models import CartItem
from apps.catalog.models import Product

from .base import BrskalnikTestCase

ZOGA = 'Nogometna žoga Pro'
PODLOGA = 'Podloga za jogo'


def znesek(besedilo):
    """'1.234,50 €' -> Decimal('1234.50')"""
    return Decimal(besedilo.replace('€', '').replace('.', '').replace(',', '.').strip())


class KosaricaTests(BrskalnikTestCase):
    def setUp(self):
        super().setUp()
        self.zoga = Product.objects.get(name=ZOGA)
        self.podloga = Product.objects.get(name=PODLOGA)
        self.meni = self.stran.locator('.marko-menu')
        self.vsebina = self.stran.locator('main')
        self.nakup = self.stran.locator('#izdelek-nakup')

    def odpri_kosarico(self, **kolicine):
        """Demo uporabniku pripravi košarico in jo odpre."""
        user = User.objects.get(username='demo@esport.si')
        for ime, kolicina in kolicine.items():
            CartItem.objects.create(user=user, product=getattr(self, ime), quantity=kolicina)
        self.prijavi()
        self.stran.goto('/pages/kosarica.html')

    def vrstica(self, ime):
        return self.stran.get_by_role('listitem').filter(has_text=ime)

    def prijavi_z_obrazcem(self):
        self.stran.fill('#prijava-email', 'demo@esport.si')
        self.stran.fill('#prijava-geslo', 'DemoEsport2026!')
        self.stran.get_by_role('button', name='Prijava').click()

    def test_dodajanje_s_strani_izdelka_in_s_seznama(self):
        self.prijavi()
        self.stran.goto(f'/pages/izdelek.html?id={self.zoga.pk}')
        self.stran.get_by_label('Količina').fill('2')
        self.nakup.get_by_role('button', name='Dodaj v košarico').click()
        expect(self.meni.get_by_role('link', name='Košarica (2)', exact=True)).to_be_visible()

        self.stran.goto('/pages/izdelki.html')
        kartica = self.stran.get_by_role('article').filter(has_text=PODLOGA)
        kartica.get_by_role('button', name='Dodaj v košarico').click()
        expect(self.stran.get_by_text('Izdelek je dodan v košarico.')).to_be_visible()
        expect(self.meni.get_by_role('link', name='Košarica (3)', exact=True)).to_be_visible()
        self.stran.get_by_role('link', name='Odpri košarico').click()

        expect(self.vrstica(ZOGA)).to_be_visible()
        expect(self.vrstica(PODLOGA)).to_be_visible()
        skupaj = self.stran.context.request.get('/api/cart/').json()['total']
        self.assertEqual(znesek(self.stran.locator('#kosarica-skupaj').inner_text()), Decimal(skupaj))

        # Zamenjava jezika prevede napis in ohrani število kosov
        self.stran.get_by_label('Jezik').select_option('en')
        expect(self.meni.get_by_role('link', name='Cart (3)', exact=True)).to_be_visible()

    def test_sprememba_kolicine_in_odstranjevanje(self):
        self.odpri_kosarico(zoga=2, podloga=1)
        skupaj = self.stran.locator('#kosarica-skupaj')
        expect(skupaj).to_have_text('74,97 €')
        # Oznaka izgine, če bi se stran ponovno naložila
        self.stran.evaluate('window.istaStran = true')

        polje = self.vrstica(ZOGA).get_by_label('Količina')
        polje.fill('3')
        polje.press('Enter')
        expect(self.vrstica(ZOGA).locator('.marko-cena')).to_have_text('74,97 €')
        expect(skupaj).to_have_text('99,96 €')

        self.vrstica(ZOGA).get_by_role('button', name='Odstrani').click()
        expect(self.vrstica(ZOGA)).to_have_count(0)
        expect(self.vrstica(PODLOGA)).to_be_visible()

        self.vrstica(PODLOGA).get_by_role('button', name='Odstrani').click()
        expect(self.vsebina.get_by_text('Vaša košarica je prazna.')).to_be_visible()
        expect(self.vsebina.get_by_text('Na blagajno')).to_be_hidden()
        self.assertTrue(self.stran.evaluate('window.istaStran'))

    def test_klik_na_odstrani_takoj_po_vnosu_kolicine(self):
        self.odpri_kosarico(zoga=2, podloga=1)
        skupaj = self.stran.locator('#kosarica-skupaj')
        polje = self.vrstica(ZOGA).get_by_label('Količina')
        polje.fill('3')

        # Pritisk miške shrani količino, gumb pa spustimo šele, ko je košarica že osvežena
        self.vrstica(PODLOGA).get_by_role('button', name='Odstrani').hover()
        self.stran.mouse.down()
        expect(skupaj).to_have_text('99,96 €')
        self.stran.mouse.up()

        expect(self.vrstica(PODLOGA)).to_have_count(0)
        expect(skupaj).to_have_text('74,97 €')

        # Sporočilo o premajhni zalogi gumba ne sme premakniti izpod miške
        polje.fill(str(self.zoga.stock + 1))
        self.vrstica(ZOGA).get_by_role('button', name='Odstrani').hover()
        self.stran.mouse.down()
        expect(self.vsebina.get_by_text('Za to količino ni dovolj zaloge.')).to_be_visible()
        expect(polje).to_have_value('3')
        self.stran.mouse.up()
        expect(self.vsebina.get_by_text('Vaša košarica je prazna.')).to_be_visible()

    def test_kolicina_nad_zalogo_se_ne_shrani(self):
        self.odpri_kosarico(zoga=2)
        polje = self.vrstica(ZOGA).get_by_label('Količina')
        polje.fill(str(self.zoga.stock + 1))
        polje.press('Enter')
        expect(self.vsebina.get_by_text('Za to količino ni dovolj zaloge.')).to_be_visible()
        expect(polje).to_have_value('2')

    def test_gost_se_po_prijavi_ali_registraciji_vrne_na_izdelek(self):
        izdelek = f'/pages/izdelek.html?id={self.zoga.pk}'
        prijava = f'/pages/prijava.html?naprej=izdelek.html%3Fid%3D{self.zoga.pk}'
        dodaj = self.nakup.get_by_role('button', name='Dodaj v košarico')
        self.stran.goto(izdelek)
        dodaj.click()
        self.pricakuj_naslov(prijava)
        self.prijavi_z_obrazcem()
        self.pricakuj_naslov(izdelek)

        self.stran.context.clear_cookies()
        self.stran.goto(izdelek)
        dodaj.click()
        self.pricakuj_naslov(prijava)
        self.stran.get_by_role('link', name='Registracija').click()
        self.stran.fill('#registracija-email', 'gost@example.com')
        self.stran.fill('#registracija-geslo', 'Skrivno-Geslo-2026')
        self.stran.fill('#registracija-ponovitev', 'Skrivno-Geslo-2026')
        self.stran.get_by_role('button', name='Registracija').click()
        self.pricakuj_naslov(izdelek)

    def test_tuj_naslov_v_naprej_vodi_na_domaco_stran(self):
        self.stran.goto('/pages/prijava.html?naprej=https://example.com')
        self.prijavi_z_obrazcem()
        self.pricakuj_naslov('/index.html')
