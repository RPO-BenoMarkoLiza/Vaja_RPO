from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Store


class StoreApiTests(APITestCase):
    def setUp(self):
        self.nm = Store.objects.create(name='ESport Novo mesto', address='Glavni trg 1',
                                       postal_code='8000', city='Novo mesto')
        Store.objects.create(name='ESport Ljubljana', address='Slovenska 10',
                             postal_code='1000', city='Ljubljana')
        Store.objects.create(name='Closed', address='X', postal_code='2000', city='Maribor', is_active=False)

    def test_public_list_hides_inactive_stores(self):
        response = self.client.get(reverse('stores:list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual([s['city'] for s in response.data], ['Ljubljana', 'Novo mesto'])

    def test_filter_by_city_and_detail(self):
        response = self.client.get(reverse('stores:list'), {'city': 'novo mesto'})
        self.assertEqual([s['name'] for s in response.data], ['ESport Novo mesto'])
        detail = self.client.get(reverse('stores:detail', args=[self.nm.pk]))
        self.assertEqual(detail.data['postal_code'], '8000')

    def test_stores_are_read_only(self):
        self.assertIn(self.client.post(reverse('stores:list'), {}).status_code, (403, 405))
