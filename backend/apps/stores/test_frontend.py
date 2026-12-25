import json
import re

from django.conf import settings
from django.test import SimpleTestCase, TestCase, override_settings


@override_settings(SERVE_FRONTEND=True)
class FrontendServingTests(TestCase):
    """Django serves the static frontend on the same origin as the API in development."""

    def test_index_and_pages_are_served(self):
        self.assertContains(self.client.get('/'), 'ESport')
        self.assertContains(self.client.get('/pages/izdelki.html'), 'izdelki-seznam')

    def test_api_routes_are_not_shadowed(self):
        self.assertEqual(self.client.get('/api/categories/').status_code, 200)
        self.assertEqual(self.client.get('/api/not-there/').status_code, 404)


class TranslationTests(SimpleTestCase):
    # Keys in HTML and in the markup that JavaScript writes, and literal keys passed to the translation helpers.
    # Keys that JavaScript puts together ("stanje_" + status) are not matched.
    KEY = re.compile(r'data-prevod(?:-placeholder)?="(\w+)"'
                     r'|\b(?:prevod|skritNapis|prikaziSporocilo)\((?:\w+, )?"(\w+)"[,)]')

    def test_languages_have_the_same_keys_and_every_used_key(self):
        sl, en, es = [json.loads((settings.FRONTEND_DIR / 'marko-jeziki' / f'{code}.json').read_text(encoding='utf-8'))
                      for code in ('sl', 'en', 'es')]
        self.assertEqual(sl.keys(), en.keys())
        self.assertEqual(sl.keys(), es.keys())

        missing = {(path.name, html or js)
                   for path in settings.FRONTEND_DIR.rglob('*') if path.suffix in ('.html', '.js')
                   for html, js in self.KEY.findall(path.read_text(encoding='utf-8')) if (html or js) not in sl}
        self.assertEqual(missing, set())
