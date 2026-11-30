from decimal import Decimal
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from apps.accounts.models import User
from apps.catalog.models import Category, Product
from .models import CartItem


class CartTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='alice')
        self.other = User.objects.create_user(username='bob')
        self.product = Product.objects.create(category=Category.objects.create(name='Sport'),
                                              name='Ball', price=Decimal('12.50'), stock=5)
        self.client.force_login(self.user)

    def add(self, quantity=1):
        return self.client.post(reverse('cart:add'), {'product_id': self.product.pk, 'quantity': quantity})

    def test_add_accumulates_updates_and_removes_with_correct_totals(self):
        self.assertEqual(self.client.get(reverse('cart:detail')).data['total'], '0.00')
        self.assertEqual(self.add(2).status_code, 200)
        response = self.add(1)
        self.assertEqual(response.data['total'], '37.50')
        self.assertEqual(len(response.data['items']), 1)
        item_id = response.data['items'][0]['id']
        response = self.client.patch(reverse('cart:item', args=[item_id]), {'quantity': 1})
        self.assertEqual(response.data['total'], '12.50')
        self.assertEqual(self.client.delete(reverse('cart:item', args=[item_id])).status_code, 204)
        self.assertEqual(self.client.get(reverse('cart:detail')).data['items'], [])

    def test_quantity_and_stock_validation_does_not_reserve_stock(self):
        for quantity in [0, -1, 6, 1000, 'bad', 1.5]:
            self.assertEqual(self.add(quantity).status_code, 400)
        self.add(4)
        self.assertEqual(self.add(2).status_code, 400)
        self.assertEqual(CartItem.objects.get().quantity, 4)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)

    def test_hidden_product_cannot_be_added_and_stale_cart_is_marked_unavailable(self):
        self.add()
        self.product.is_active = False
        self.product.save()
        self.assertEqual(self.add().status_code, 404)
        response = self.client.get(reverse('cart:detail'))
        self.assertFalse(response.data['items'][0]['is_available'])

    def test_cart_is_private_and_clear_only_removes_own_items(self):
        other_item = CartItem.objects.create(user=self.other, product=self.product, quantity=1)
        self.add()
        self.assertEqual(len(self.client.get(reverse('cart:detail')).data['items']), 1)
        url = reverse('cart:item', args=[other_item.pk])
        self.assertEqual(self.client.patch(url, {'quantity': 2}).status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.assertEqual(self.client.delete(reverse('cart:detail')).status_code, 204)
        self.assertTrue(CartItem.objects.filter(pk=other_item.pk).exists())
        self.client.logout()
        self.assertEqual(self.client.get(reverse('cart:detail')).status_code, 403)
        self.assertEqual(self.add().status_code, 403)

    def test_authenticated_cart_mutations_require_csrf(self):
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post(reverse('cart:add'), {'product_id': self.product.pk, 'quantity': 1}).status_code, 403)
        csrf = client.get(reverse('accounts:csrf')).data['csrfToken']
        self.assertEqual(client.post(reverse('cart:add'), {'product_id': self.product.pk, 'quantity': 1}, HTTP_X_CSRFTOKEN=csrf).status_code, 200)
