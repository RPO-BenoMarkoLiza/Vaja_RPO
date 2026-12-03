from django.conf import settings
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from apps.cart.models import CartItem
from apps.catalog.models import Category, Product
from .models import User


class LanguageSwitchTests(APITestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)
        self.url = reverse('accounts:language')
        self.category = Category.objects.create(
            name='Original category', description='Original category description',
            name_en='Balls', name_es='Pelotas', name_sl='Žoge',
            description_en='Sports balls', description_es='Pelotas deportivas',
            description_sl='Športne žoge',
        )
        self.product = Product.objects.create(
            category=self.category, name='Original product', description='Original description',
            name_en='Ball', name_es='Pelota', name_sl='Žoga',
            description_en='A ball', description_es='Una pelota', description_sl='Ena žoga',
            price='12.50', stock=10,
        )

    def switch(self, language):
        token = self.client.get(reverse('accounts:csrf')).data['csrfToken']
        return self.client.post(self.url, {'language': language}, format='json', HTTP_X_CSRFTOKEN=token)

    def test_anonymous_switch_updates_catalog_and_persists_over_browser_header(self):
        for code in ['es', 'sl', 'en']:
            with self.subTest(language=code):
                response = self.switch(code)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data, {'language': code})
                self.assertEqual(response['Content-Language'], code)
                cookie = response.cookies[settings.LANGUAGE_COOKIE_NAME]
                self.assertEqual(cookie['max-age'], 365 * 24 * 60 * 60)
                self.assertEqual(cookie['path'], '/')
                # Later requests send the saved cookie, even with a conflicting header.
                response = self.client.get(self.url, HTTP_ACCEPT_LANGUAGE='es' if code != 'es' else 'en')
                self.assertEqual(response.data['language'], code)
                category = self.client.get(reverse('catalog:category-list')).data[0]
                self.assertEqual(category['name'], getattr(self.category, 'name_' + code))
                self.assertEqual(category['description'], getattr(self.category, 'description_' + code))
                for url in [reverse('catalog:product-list'), reverse('catalog:product-detail', args=[self.product.pk])]:
                    response = self.client.get(url)
                    product = response.data[0] if isinstance(response.data, list) else response.data
                    self.assertEqual(product['name'], getattr(self.product, 'name_' + code))
                    self.assertEqual(product['description'], getattr(self.product, 'description_' + code))
                    self.assertEqual(product['category'], category)
                    self.assertEqual(response['Content-Language'], code)

    def test_preference_is_restored_from_cookies_and_isolated_between_browsers(self):
        self.switch('sl')
        restored = APIClient()
        restored.cookies = self.client.cookies.copy()
        self.assertEqual(restored.get(self.url).data['language'], 'sl')
        unrelated = APIClient()
        self.assertEqual(unrelated.get(self.url).data['language'], 'en')
        self.assertEqual(self.client.get(self.url).data['language'], 'sl')

    def test_language_negotiation_and_unsupported_header_fallback(self):
        for header, expected in [('', 'en'), ('es-MX', 'es'), ('sl-SI', 'sl'),
                                 ('fr', 'en'), ('fr;q=1,es;q=0.8', 'es')]:
            with self.subTest(header=header):
                response = self.client.get(self.url, HTTP_ACCEPT_LANGUAGE=header)
                self.assertEqual(response.data['language'], expected)
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = 'invalid'
        self.assertEqual(self.client.get(self.url, HTTP_ACCEPT_LANGUAGE='es').data['language'], 'es')

    def test_invalid_or_csrf_missing_switch_does_not_change_preference(self):
        self.switch('es')
        for value in ['SLO', 'fr', '', None, ['sl']]:
            with self.subTest(value=value):
                self.assertEqual(self.switch(value).status_code, 400)
                self.assertEqual(self.client.get(self.url).data['language'], 'es')
        response = self.client.post(self.url, {'language': 'sl'}, format='json')
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.client.get(self.url).data['language'], 'es')

    def test_missing_translations_fall_back_independently_to_original_fields(self):
        self.product.name_es = ''
        self.product.save()
        self.category.description_es = ''
        self.category.save()
        self.switch('es')
        response = self.client.get(reverse('catalog:product-detail', args=[self.product.pk]))
        self.assertEqual(response.data['name'], self.product.name)
        self.assertEqual(response.data['description'], self.product.description_es)
        self.assertEqual(response.data['category']['name'], self.category.name_es)
        self.assertEqual(response.data['category']['description'], self.category.description)

    def test_switch_translates_validation_errors(self):
        expected = {
            'en': 'Must be a positive integer.',
            'es': 'Debe ser un entero positivo.',
            'sl': 'Vrednost mora biti pozitivno celo število.',
        }
        for code, message in expected.items():
            self.switch(code)
            response = self.client.get(reverse('catalog:product-list'), {'category': 0})
            self.assertEqual(response.status_code, 400)
            self.assertEqual(str(response.data['category']), message)

    def test_signed_in_switch_translates_cart_without_changing_contents(self):
        user = User.objects.create_user(username='language-user')
        self.client.force_login(user)
        item = CartItem.objects.create(user=user, product=self.product, quantity=2)
        for code in ['en', 'es', 'sl']:
            self.assertEqual(self.switch(code).status_code, 200)
            response = self.client.get(reverse('cart:detail'))
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data['total'], '25.00')
            self.assertEqual(response.data['items'][0]['id'], item.pk)
            self.assertEqual(response.data['items'][0]['quantity'], 2)
            self.assertEqual(response.data['items'][0]['product']['name'], getattr(self.product, 'name_' + code))
