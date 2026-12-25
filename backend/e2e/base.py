"""Osnova za preizkuse v pravem brskalniku (Playwright, Chromium).

    pip install -r requirements-dev.txt
    python -m playwright install chromium
    python manage.py test e2e --pattern "e2e_*.py"

Datoteke se imenujejo e2e_*.py, zato jih navaden `manage.py test` ne zažene.
"""
import os
import threading
from io import StringIO

from django.conf import settings
from django.contrib.staticfiles.handlers import StaticFilesHandler
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.management import call_command
from playwright.sync_api import expect, sync_playwright

from apps.accounts.models import User

# Playwright v glavni niti poganja zanko asyncio, zato bi Django sicer zavrnil dostop do baze.
os.environ.setdefault('DJANGO_ALLOW_ASYNC_UNSAFE', 'true')


class ZaporedniStreznik(StaticFilesHandler):
    """Vse niti strežnika si delijo eno povezavo do baze v pomnilniku, zato zahteve obdelamo eno za drugo."""
    zaklep = threading.Lock()

    def __call__(self, environ, start_response):
        with self.zaklep:
            return super().__call__(environ, start_response)


class BrskalnikTestCase(StaticLiveServerTestCase):
    static_handler = ZaporedniStreznik

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        cls.brskalnik = playwright.chromium.launch()
        cls.addClassCleanup(cls.brskalnik.close)

    def setUp(self):
        # Tabele se po vsakem preizkusu izpraznijo, zato podatke naložimo vsakič znova.
        call_command('seed_demo', users=True, stdout=StringIO())
        kontekst = self.brskalnik.new_context(base_url=self.live_server_url)
        self.addCleanup(kontekst.close)
        self.stran = kontekst.new_page()
        # Stran naj konča svoje branje, preden Django po preizkusu izprazni tabele.
        self.addCleanup(self.stran.wait_for_load_state, 'networkidle')

    def prijavi(self, email='demo@esport.si'):
        """Prijavi uporabnika s sejnim piškotkom, brez obrazca za prijavo."""
        self.client.force_login(User.objects.get(username=email))
        self.stran.context.add_cookies([{
            'name': settings.SESSION_COOKIE_NAME,
            'value': self.client.cookies[settings.SESSION_COOKIE_NAME].value,
            'url': self.live_server_url,
        }])

    def pricakuj_naslov(self, pot):
        expect(self.stran).to_have_url(self.live_server_url + pot)
