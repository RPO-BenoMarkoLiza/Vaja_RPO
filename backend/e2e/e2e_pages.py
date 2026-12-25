import json
import re

from django.conf import settings
from django.core import mail
from django.test import override_settings
from playwright.sync_api import expect

from apps.accounts.models import User
from apps.cart.models import CartItem
from apps.catalog.models import Product
from apps.orders.models import Order
from apps.orders.services import place_order

from .base import BrskalnikTestCase

# Kratica, enaka v vseh jezikih
BREZ_PREVODA = {'CVC'}


class StraniTests(BrskalnikTestCase):
    def setUp(self):
        super().setUp()
        self.vsebina = self.stran.locator('main')
        self.jezik = self.stran.locator('#izbira-jezika')

    def test_poslovalnice_in_izbira_kraja(self):
        self.stran.goto('/pages/poslovalnice.html')
        poslovalnice = self.vsebina.get_by_role('listitem')
        expect(poslovalnice).to_have_count(3)
        for ime, *podatki in [
            ('ESport Novo mesto', 'Glavni trg 12', '8000 Novo mesto', 'Pon–Pet 8–20, Sob 8–14', '07 332 10 10'),
            ('ESport Ljubljana BTC', 'Šmartinska cesta 152', '1000 Ljubljana', 'Pon–Sob 9–21', '01 585 20 20'),
            ('ESport Maribor', 'Gosposka ulica 5', '2000 Maribor', 'Pon–Pet 8–19, Sob 8–13', '02 250 30 30'),
        ]:
            for podatek in podatki:
                expect(poslovalnice.filter(has_text=ime)).to_contain_text(podatek)

        self.stran.get_by_label('Kraj').select_option('Maribor')
        expect(poslovalnice).to_have_count(1)
        expect(poslovalnice.get_by_role('heading')).to_have_text('ESport Maribor')
        expect(poslovalnice.get_by_role('link', name='Pokaži na zemljevidu')).to_have_attribute(
            'href', re.compile(r'^https://www\.openstreetmap\.org/\?mlat=46\.558000&mlon=15\.645700'))

    def test_vse_strani_so_v_anglescini_in_imajo_isti_meni(self):
        user = User.objects.get(username='demo@esport.si')
        zoga = Product.objects.get(name='Nogometna žoga Pro')
        CartItem.objects.create(user=user, product=zoga, quantity=1)
        narocilo = place_order(user, {'full_name': 'Ana Novak', 'address': 'Ljubljanska cesta 15', 'city': 'Novo mesto',
                                      'postal_code': '8000', 'country': 'Slovenija'}, Order.PaymentMethod.CARD)
        CartItem.objects.create(user=user, product=zoga, quantity=1)
        self.prijavi()

        sl, en = [json.loads((settings.FRONTEND_DIR / 'marko-jeziki' / f'{jezik}.json').read_text(encoding='utf-8'))
                  for jezik in ('sl', 'en')]
        self.stran.goto('/index.html')
        self.jezik.select_option('en')
        expect(self.stran.locator('html')).to_have_attribute('lang', 'en')
        self.stran.wait_for_load_state('networkidle')
        # Imena izdelkov, kategorij in poslovalnic pridejo iz API-ja
        dovoljeno = BREZ_PREVODA | set(en.values())
        for pot in ('products', 'categories', 'stores'):
            dovoljeno |= {vrstica['name'] for vrstica in self.stran.context.request.get(f'/api/{pot}/').json()}

        parametri = {'izdelek.html': f'?id={zoga.pk}', 'narocilo.html': f'?id={narocilo.pk}'}
        strani = ['/index.html'] + [f'/pages/{datoteka.name}{parametri.get(datoteka.name, "")}'
                                    for datoteka in sorted((settings.FRONTEND_DIR / 'pages').glob('*.html'))]
        meni = None
        for pot in strani:
            with self.subTest(pot=pot):
                self.stran.goto(pot)
                self.stran.wait_for_load_state('networkidle')
                self.pricakuj_naslov(pot)
                expect(self.vsebina).to_have_count(1)

                oznacena = self.stran.locator('[data-prevod]').evaluate_all(
                    'elementi => elementi.map(e => [e.dataset.prevod, e.textContent])')
                self.assertEqual([], [(kljuc, besedilo) for kljuc, besedilo in oznacena
                                      if sl[kljuc] != en[kljuc] and besedilo == sl[kljuc]])

                # Vsak kos besedila posebej, ker ima gumb ali naslov lahko ob prevodu še število
                besedila = self.vsebina.locator('h1, h2, label, button').evaluate_all('''elementi => elementi.flatMap(e => {
                    const deli = document.createNodeIterator(e, NodeFilter.SHOW_TEXT);
                    const najdeno = [];
                    for (let del; (del = deli.nextNode());) najdeno.push(del.textContent.trim());
                    return najdeno.filter(besedilo => /\\p{L}/u.test(besedilo));
                })''')
                self.assertTrue(besedila)
                self.assertEqual(set(), set(besedila) - dovoljeno)

                povezave = self.stran.locator('#glava-navigacija a').evaluate_all('elementi => elementi.map(e => e.href)')
                meni = meni or povezave
                self.assertEqual(povezave, meni)
                self.assertIn(self.live_server_url + '/pages/poslovalnice.html', povezave)

    def test_tema_z_zacetne_strani_velja_na_prijavi(self):
        self.stran.goto('/')
        self.stran.get_by_label('Tema').select_option('kontrast')
        self.stran.goto('/pages/prijava.html')
        expect(self.stran.locator('html')).to_have_attribute('data-tema', 'kontrast')
        expect(self.stran.locator('body')).to_have_css('background-color', 'rgb(0, 0, 0)')

    def test_ponastavitev_gesla_s_povezavo_iz_eposte(self):
        self.stran.goto('/pages/prijava.html')
        self.stran.get_by_role('link', name='Ste pozabili geslo?').click()
        self.stran.get_by_label('E-pošta').fill('demo@esport.si')
        self.jezik.select_option('en')
        expect(self.stran.get_by_label('Email')).to_have_value('demo@esport.si')
        with override_settings(FRONTEND_URL=self.live_server_url):
            self.stran.get_by_role('button', name='Send link').click()
            expect(self.stran.get_by_text('If the account exists')).to_be_visible()
        self.jezik.select_option('sl')
        expect(self.stran.get_by_text('Če račun obstaja')).to_be_visible()

        self.stran.goto(re.search(r'http\S+', mail.outbox[0].body).group())
        novo = self.stran.get_by_label('Novo geslo')
        sporocilo = self.stran.locator('#novo-geslo-form .esport-sporocilo')
        novo.fill('12345678')
        self.stran.get_by_role('button', name='Shrani novo geslo').click()
        expect(sporocilo).not_to_be_empty()
        # Sporočila API-ja stran ne zna prevesti, zato v drugem jeziku ne sme ostati
        self.jezik.select_option('en')
        expect(sporocilo).to_be_empty()
        self.jezik.select_option('sl')

        novo.fill('Novo-Geslo-2026')
        self.stran.get_by_role('button', name='Shrani novo geslo').click()
        expect(self.stran.get_by_text('Geslo je spremenjeno.')).to_be_visible()
        self.vsebina.get_by_role('link', name='Prijava').click()
        self.stran.get_by_label('E-pošta').fill('demo@esport.si')
        self.stran.get_by_label('Geslo', exact=True).fill('Novo-Geslo-2026')
        self.stran.get_by_role('button', name='Prijava').click()
        self.pricakuj_naslov('/index.html')

    def test_shranjevanje_profila(self):
        self.prijavi()
        self.stran.goto('/pages/profil.html')
        expect(self.stran.get_by_label('Ime', exact=True)).to_have_value('Ana')
        self.stran.get_by_label('Kraj').fill('Ljubljana')
        self.jezik.select_option('en')
        expect(self.stran.get_by_label('City')).to_have_value('Ljubljana')
        self.stran.get_by_role('button', name='Save changes').click()
        expect(self.stran.get_by_text('Your changes have been saved.')).to_be_visible()
        self.jezik.select_option('sl')
        expect(self.stran.get_by_text('Spremembe so shranjene.')).to_be_visible()

        self.stran.reload()
        expect(self.stran.get_by_label('Kraj')).to_have_value('Ljubljana')
        self.stran.get_by_label('Kraj').fill('Celje')
        self.stran.get_by_role('button', name='Prekliči').click()
        expect(self.stran.get_by_label('Kraj')).to_have_value('Ljubljana')
