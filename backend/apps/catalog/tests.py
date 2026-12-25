from decimal import Decimal
from io import StringIO

from django.conf import settings
from django.core.management import call_command
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.cart.models import CartItem
from apps.orders.models import Order
from apps.orders.services import place_order
from .models import Category, Product


class CatalogTests(APITestCase):

    def setUp(self):
        self.football = Category.objects.create(
            name="Nogomet"
        )

        self.basketball = Category.objects.create(
            name="Košarka"
        )

        self.product = Product.objects.create(
            category=self.football,
            name="Nogometna žoga",
            description="Žoga za nogomet.",
            price=Decimal("24.99"),
            stock=30,
        )

        self.inactive_product = Product.objects.create(
            category=self.football,
            name="Skriti izdelek",
            price=Decimal("19.99"),
            is_active=False,
        )

    def test_category_list(self):
        response = self.client.get(
            reverse("catalog:category-list")
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_product_list(self):
        response = self.client.get(
            reverse("catalog:product-list")
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.product.id)

    def test_product_detail(self):
        response = self.client.get(
            reverse("catalog:product-detail", args=[self.product.id])
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], self.product.name)
        self.assertEqual(response.data["price"], "24.99")

    def test_inactive_product_detail(self):
        response = self.client.get(
            reverse(
                "catalog:product-detail",
                args=[self.inactive_product.id],
            )
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_filter_by_category(self):
        response = self.client.get(
            reverse("catalog:product-list"),
            {"category": self.football.id},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_empty_category(self):
        response = self.client.get(
            reverse("catalog:product-list"),
            {"category": self.basketball.id},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_invalid_category(self):
        response = self.client.get(
            reverse("catalog:product-list"),
            {"category": "abc"},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_product_not_found(self):
        response = self.client.get(
            reverse("catalog:product-detail", args=[99999])
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_search_and_price_ordering_preserve_array_response(self):
        expensive = Product.objects.create(category=self.football, name='Premium', price='99.00', stock=1)
        url = reverse('catalog:product-list')
        response = self.client.get(url, {'search': 'Nogometna'})
        self.assertEqual([item['id'] for item in response.data], [self.product.pk])
        response = self.client.get(url, {'ordering': '-price'})
        self.assertEqual(response.data[0]['id'], expensive.pk)

    def test_translated_catalog_and_fallback(self):
        self.product.name_es = 'Pelota'
        self.product.name_sl = 'Žoga'
        self.product.name_en = 'Ball'
        self.product.save()
        url = reverse('catalog:product-detail', args=[self.product.pk])
        for code, expected in [('en', 'Ball'), ('es', 'Pelota'), ('sl', 'Žoga')]:
            response = self.client.get(url, HTTP_ACCEPT_LANGUAGE=code)
            self.assertEqual(response.data['name'], expected)
            self.assertEqual(response.data['description'], self.product.description)
            self.assertEqual(response['Content-Language'], code)
        response = self.client.get(reverse('catalog:product-list'), {'search': 'Pelota'})
        self.assertEqual(len(response.data), 1)

    def test_custom_validation_messages_are_translated(self):
        url = reverse('catalog:product-list')
        es = self.client.get(url, {'category': 0}, HTTP_ACCEPT_LANGUAGE='es')
        sl = self.client.get(url, {'category': 0}, HTTP_ACCEPT_LANGUAGE='sl')
        self.assertEqual(str(es.data['category']), 'Debe ser un entero positivo.')
        self.assertEqual(str(sl.data['category']), 'Vrednost mora biti pozitivno celo število.')


class ProductAdminTests(APITestCase):

    def test_saving_the_list_keeps_stock_that_an_order_took_meanwhile(self):
        category = Category.objects.create(name='Fitnes')
        ball = Product.objects.create(category=category, name='Žoga', price='20.00', stock=5)
        mat = Product.objects.create(category=category, name='Podloga', price='10.00', stock=5)
        self.client.force_login(User.objects.create_superuser('staff'))
        url = reverse('admin:catalog_product_changelist')
        formset = self.client.get(url).context['cl'].formset

        customer = User.objects.create_user('ana')
        CartItem.objects.create(user=customer, product=ball, quantity=3)
        place_order(customer, {}, Order.PaymentMethod.CARD)

        # The browser sends every field of every row, as the page showed it.
        data = {field.html_name: field.value() for form in [formset.management_form, *formset] for field in form}
        price = next(form['price'] for form in formset if form.instance == mat)
        self.client.post(url, {**data, price.html_name: '12.00', '_save': 'Save'})

        mat.refresh_from_db()
        ball.refresh_from_db()
        self.assertEqual(mat.price, Decimal('12.00'))
        self.assertEqual(ball.stock, 2)


class SeedDemoTests(APITestCase):

    def test_products_have_their_own_picture_and_a_spanish_description(self):
        call_command('seed_demo', stdout=StringIO())
        url = reverse('catalog:product-list')
        sl = self.client.get(url, HTTP_ACCEPT_LANGUAGE='sl').data
        es = self.client.get(url, HTTP_ACCEPT_LANGUAGE='es').data

        images = {item['image'] for item in sl}
        self.assertEqual(len(images), 18)
        for image in images:
            self.assertTrue(image.startswith('/slike/izdelki/'), image)
            self.assertTrue((settings.FRONTEND_DIR / image.lstrip('/')).is_file(), image)

        slovenian = {item['id']: item['description'] for item in sl}
        self.assertEqual([item['name'] for item in es if item['description'] == slovenian[item['id']]], [])

    def seed_users(self):
        output = StringIO()
        call_command('seed_demo', users=True, stdout=output)
        return output.getvalue()

    def test_demo_orders_in_four_states_are_created_once(self):
        self.assertIn('4 demo orders', self.seed_users())

        orders = {order.status: order for order in Order.objects.all()}
        self.assertEqual({
            status: ([event.status for event in order.history.all()], order.payment_method, order.payment_status,
                     [payment.status for payment in order.payments.all()])
            for status, order in orders.items()
        }, {
            'placed': (['placed'], 'card', 'pending', []),
            'shipped': (['placed', 'processing', 'shipped'], 'card', 'paid', ['succeeded']),
            'delivered': (['placed', 'processing', 'shipped', 'delivered'], 'cash_on_delivery', 'paid', ['succeeded']),
            'cancelled': (['placed', 'cancelled'], 'card', 'refunded', ['succeeded', 'refunded']),
        })
        for order in orders.values():
            with self.subTest(status=order.status):
                times = [event.created_at for event in order.history.all()]
                self.assertEqual(times, sorted(set(times)))
                self.assertEqual(order.created_at, times[0])
                self.assertLess(times[-1], timezone.now())
                for payment in order.payments.all():
                    self.assertTrue(times[0] < payment.created_at <= times[-1])
                for item in order.items.select_related('product'):
                    self.assertEqual(item.product_name, item.product.name_sl)
        charge, refund = orders['cancelled'].payments.all()
        self.assertLess(charge.created_at, refund.created_at)
        self.assertEqual(orders['cancelled'].cancelled_at, orders['cancelled'].history.last().created_at)

        stock = dict(Product.objects.values_list('name', 'stock'))
        self.assertIn('Demo orders skipped', self.seed_users())
        self.assertEqual(Order.objects.count(), 4)
        self.assertEqual(dict(Product.objects.values_list('name', 'stock')), stock)

    def test_a_filled_cart_of_the_demo_user_is_kept(self):
        call_command('seed_demo', stdout=StringIO())
        user = User.objects.create_user('demo@esport.si')
        CartItem.objects.create(user=user, product=Product.objects.first(), quantity=2)

        self.assertIn('Demo orders skipped', self.seed_users())
        self.assertEqual(CartItem.objects.get(user=user).quantity, 2)
        self.assertFalse(Order.objects.exists())

    @override_settings(DEBUG=False)
    def test_no_staff_account_without_debug(self):
        self.assertIn('Warning', self.seed_users())
        self.assertFalse(User.objects.filter(is_staff=True).exists())

    @override_settings(DEBUG=True)
    def test_staff_account_with_debug_opens_the_order_list(self):
        self.assertIn('admin@esport.si', self.seed_users())
        self.assertTrue(self.client.login(username='admin@esport.si', password='AdminEsport2026!'))
        self.assertContains(self.client.get(reverse('admin:orders_order_changelist')), '4 orders')
