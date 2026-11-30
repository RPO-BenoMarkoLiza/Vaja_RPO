from decimal import Decimal
from django.urls import reverse
from rest_framework.test import APITestCase
from apps.accounts.models import User
from apps.cart.models import CartItem
from apps.catalog.models import Category, Product
from .models import Order


class OrderTests(APITestCase):
    address = {'full_name': 'Alice Example', 'address': 'Main Street 1', 'city': 'Novo mesto',
               'postal_code': '8000', 'country': 'Slovenia'}

    def setUp(self):
        self.user = User.objects.create_user(username='alice')
        self.other = User.objects.create_user(username='bob')
        self.category = Category.objects.create(name='Sport')
        self.product = Product.objects.create(category=self.category, name='Ball', price='12.50', stock=5)
        self.client.force_login(self.user)

    def checkout(self, **extra):
        return self.client.post(reverse('orders:list'), {**self.address, **extra}, format='json')

    def test_checkout_uses_current_server_prices_and_preserves_history(self):
        CartItem.objects.create(user=self.user, product=self.product, quantity=2)
        self.product.price = Decimal('13.25')
        self.product.save()
        response = self.checkout(total='0.01', user=self.other.pk, status='cancelled')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['total'], '26.50')
        self.assertEqual(response.data['status'], 'placed')
        self.assertEqual(Order.objects.get().user, self.user)
        self.assertFalse(self.user.cart_items.exists())
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
        self.product.price = Decimal('99.00')
        self.product.name = 'Renamed'
        self.product.save()
        detail = self.client.get(reverse('orders:detail', args=[response.data['id']]))
        self.assertEqual(detail.data['total'], '26.50')
        self.assertEqual(detail.data['items'][0]['product_name'], 'Ball')
        self.assertEqual(len(self.client.get(reverse('orders:list')).data), 1)
        self.assertEqual(self.checkout().status_code, 400)

    def test_checkout_failure_rolls_back_earlier_stock_deductions_and_keeps_cart(self):
        second = Product.objects.create(category=self.category, name='Shoes', price='30.00', stock=0)
        CartItem.objects.create(user=self.user, product=self.product, quantity=2)
        CartItem.objects.create(user=self.user, product=second, quantity=1)
        self.assertEqual(self.checkout().status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)
        self.assertEqual(self.user.cart_items.count(), 2)
        self.assertFalse(Order.objects.exists())

    def test_checkout_rejects_inactive_product_and_missing_address(self):
        CartItem.objects.create(user=self.user, product=self.product, quantity=1)
        self.assertEqual(self.client.post(reverse('orders:list'), {}).status_code, 400)
        self.product.is_active = False
        self.product.save()
        self.assertEqual(self.checkout().status_code, 400)
        self.assertFalse(Order.objects.exists())

    def test_two_buyers_cannot_purchase_more_than_available_stock(self):
        CartItem.objects.create(user=self.user, product=self.product, quantity=4)
        CartItem.objects.create(user=self.other, product=self.product, quantity=4)
        self.assertEqual(self.checkout().status_code, 201)
        self.client.force_login(self.other)
        self.assertEqual(self.checkout().status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)
        self.assertTrue(self.other.cart_items.exists())

    def test_cancel_restores_stock_once_and_is_private(self):
        CartItem.objects.create(user=self.user, product=self.product, quantity=2)
        order_id = self.checkout().data['id']
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse('orders:list')).data, [])
        self.assertEqual(self.client.get(reverse('orders:detail', args=[order_id])).status_code, 404)
        url = reverse('orders:cancel', args=[order_id])
        self.assertEqual(self.client.post(url).status_code, 404)
        self.client.force_login(self.user)
        for _ in range(2):
            response = self.client.post(url)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data['status'], 'cancelled')
            self.assertIsNotNone(response.data['cancelled_at'])
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)
        self.assertFalse(self.user.cart_items.exists())

    def test_orders_require_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse('orders:list')).status_code, 403)
        self.assertEqual(self.checkout().status_code, 403)
