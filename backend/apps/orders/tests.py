from datetime import timedelta
from decimal import Decimal
from django.contrib.auth.models import Permission
from django.core.management import call_command
from django.test import Client, TransactionTestCase
from django.urls import reverse
from django.utils import timezone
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

    def card_order(self):
        CartItem.objects.create(user=self.user, product=self.product, quantity=2)
        return Order.objects.get(pk=self.checkout(payment_method='card').data['id'])

    def pay(self, order, card_number='4242 4242 4242 4242', **extra):
        # A card is still valid in its expiry month.
        data = {'card_number': card_number, 'expiry': timezone.localdate().strftime('%m/%y'), 'cvc': '987'}
        return self.client.post(reverse('orders:pay', args=[order.pk]), {**data, **extra}, format='json')

    def assert_not_payable(self, order, status_code=400):
        payments = order.payments.count()
        for card_number in ['4242424242424242', '4000000000000002']:
            self.assertEqual(self.pay(order, card_number).status_code, status_code)
        self.assertEqual(order.payments.count(), payments)

    def test_card_checkout_waits_for_payment_and_charges_the_order_total(self):
        CartItem.objects.create(user=self.user, product=self.product, quantity=2)
        response = self.checkout(payment_method='card')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['payment_status'], 'pending')
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
        self.assertFalse(self.user.cart_items.exists())
        order = Order.objects.get()
        response = self.pay(order)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['payment_status'], 'paid')
        payment = order.payments.get()
        self.assertEqual((payment.status, payment.amount, payment.card_last4),
                         ('succeeded', Decimal('25.00'), '4242'))

    def test_declined_payment_is_kept_and_can_be_retried(self):
        order = self.card_order()
        response = self.pay(order, '4000 0000 0000 0002')
        self.assertEqual(response.status_code, 402)
        self.assertEqual(response.data['detail'], 'The card was declined.')
        self.assertEqual(order.payments.get().status, 'declined')
        order.refresh_from_db()
        self.assertEqual(order.payment_status, 'pending')
        response = self.pay(order)
        self.assertEqual(response.data['payment_status'], 'paid')
        self.assertEqual([payment['status'] for payment in response.data['payments']], ['declined', 'succeeded'])

    def test_card_outside_test_list_is_rejected_and_never_echoed(self):
        order = self.card_order()
        response = self.pay(order, '4111111111111111')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(list(response.data), ['card_number'])
        self.client.credentials(HTTP_ACCEPT='text/html')
        for content in [response.content, self.pay(order, '4111111111111111').content]:
            self.assertNotIn(b'4111111111111111', content)
            self.assertNotIn(b'987', content)
        self.assertFalse(order.payments.exists())

    def test_expired_card_is_rejected(self):
        order = self.card_order()
        last_month = timezone.localdate().replace(day=1) - timedelta(days=1)
        response = self.pay(order, expiry=last_month.strftime('%m/%y'))
        self.assertEqual(response.status_code, 400)
        self.assertIn('expiry', response.data)
        self.assertFalse(order.payments.exists())

    def test_paid_order_cannot_be_paid_again(self):
        order = self.card_order()
        self.pay(order)
        self.assert_not_payable(order)

    def test_cancelled_order_cannot_be_paid(self):
        order = self.card_order()
        self.client.post(reverse('orders:cancel', args=[order.pk]))
        self.assert_not_payable(order)

    def test_checkout_defaults_to_cash_on_delivery_which_takes_no_card(self):
        CartItem.objects.create(user=self.user, product=self.product, quantity=1)
        self.assertEqual(self.checkout().data['payment_method'], 'cash_on_delivery')
        self.assert_not_payable(Order.objects.get())

    def test_another_users_order_cannot_be_paid(self):
        order = self.card_order()
        self.client.force_login(self.other)
        self.assert_not_payable(order, status_code=404)

    def test_cancelling_a_paid_order_refunds_and_restores_stock_once(self):
        order = self.card_order()
        self.pay(order)
        for _ in range(2):
            response = self.client.post(reverse('orders:cancel', args=[order.pk]))
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data['payment_status'], 'refunded')
            self.assertEqual([(payment['status'], payment['amount']) for payment in response.data['payments']],
                             [('succeeded', '25.00'), ('refunded', '25.00')])
            self.product.refresh_from_db()
            self.assertEqual(self.product.stock, 5)

    def staff_action(self, action, *orders, permissions=('view_order', 'change_order')):
        """Run an admin action as staff and return the shown messages."""
        staff, _ = User.objects.get_or_create(username='staff', is_staff=True)
        staff.user_permissions.set(Permission.objects.filter(codename__in=permissions))
        admin = Client()
        admin.force_login(staff)
        response = admin.post(reverse('admin:orders_order_changelist'),
                              {'action': action, '_selected_action': [order.pk for order in orders]}, follow=True)
        return [(message.level_tag, str(message)) for message in response.context['messages']]

    def order_data(self, order):
        return self.client.get(reverse('orders:detail', args=[order.pk])).data

    def reached(self, order):
        return [event['status'] for event in self.order_data(order)['history']]

    def test_staff_move_a_paid_order_to_delivered_and_each_step_is_recorded_once(self):
        order = self.card_order()
        self.pay(order)
        refused = ('error', f'{order}: This step does not follow the current status of the order.')
        for action in ['mark_processing', 'mark_shipped', 'mark_delivered']:
            self.assertEqual(self.staff_action(action, order), [('success', 'Orders updated: 1.')])
            self.assertEqual(self.staff_action(action, order), [refused])
        data = self.order_data(order)
        self.assertEqual(data['status'], 'delivered')
        self.assertEqual([event['status'] for event in data['history']],
                         ['placed', 'processing', 'shipped', 'delivered'])
        for event in data['history']:
            self.assertEqual(list(event), ['status', 'created_at'])
            self.assertIsNotNone(event['created_at'])
        self.assertEqual([event.changed_by.username for event in order.history.all()],
                         ['alice', 'staff', 'staff', 'staff'])
        self.assertEqual(order.payments.count(), 1)

    def test_staff_action_reports_refused_orders_and_still_moves_the_valid_one(self):
        unpaid, paid = self.card_order(), self.card_order()
        self.pay(paid)
        self.assertCountEqual(self.staff_action('mark_processing', unpaid, paid), [
            ('error', f'{unpaid}: This order has not been paid yet.'), ('success', 'Orders updated: 1.')])
        self.assertCountEqual(self.staff_action('mark_shipped', unpaid, paid), [
            ('error', f'{unpaid}: This step does not follow the current status of the order.'),
            ('success', 'Orders updated: 1.')])
        self.assertEqual(self.reached(unpaid), ['placed'])
        self.assertEqual(self.order_data(unpaid)['status'], 'placed')
        self.assertEqual(self.reached(paid), ['placed', 'processing', 'shipped'])

    def test_delivering_a_cash_on_delivery_order_records_its_payment(self):
        CartItem.objects.create(user=self.user, product=self.product, quantity=2)
        order = Order.objects.get(pk=self.checkout().data['id'])
        self.staff_action('mark_processing', order)
        self.staff_action('mark_shipped', order)
        self.assertEqual(self.order_data(order)['payment_status'], 'pending')
        self.staff_action('mark_delivered', order)
        data = self.order_data(order)
        self.assertEqual(data['payment_status'], 'paid')
        self.assertEqual([(payment['status'], payment['amount']) for payment in data['payments']],
                         [('succeeded', '25.00')])

    def test_only_staff_can_cancel_an_order_in_processing(self):
        order = self.card_order()
        self.pay(order)
        self.staff_action('mark_processing', order)
        self.assertEqual(self.client.post(reverse('orders:cancel', args=[order.pk])).status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
        self.assertEqual(self.order_data(order)['payment_status'], 'paid')
        for _ in range(2):
            self.staff_action('cancel_and_restore_stock', order)
            self.product.refresh_from_db()
            self.assertEqual(self.product.stock, 5)
            data = self.order_data(order)
            self.assertEqual((data['status'], data['payment_status']), ('cancelled', 'refunded'))
            self.assertEqual([payment['status'] for payment in data['payments']], ['succeeded', 'refunded'])
            self.assertEqual(self.reached(order), ['placed', 'processing', 'cancelled'])
        self.assertEqual(order.history.last().changed_by.username, 'staff')

    def test_staff_actions_need_the_change_order_permission(self):
        CartItem.objects.create(user=self.user, product=self.product, quantity=1)
        order = Order.objects.get(pk=self.checkout().data['id'])
        for action in ['mark_processing', 'cancel_and_restore_stock']:
            self.staff_action(action, order, permissions=['view_order'])
            self.assertEqual(self.reached(order), ['placed'])


class OrderHistoryMigrationTests(TransactionTestCase):
    def test_existing_orders_get_events_at_their_own_dates(self):
        user = User.objects.create_user(username='alice')
        placed_at = timezone.now() - timedelta(days=3)
        cancelled_at = timezone.now() - timedelta(days=2)
        placed = Order.objects.create(user=user)
        cancelled = Order.objects.create(user=user, status='cancelled', cancelled_at=cancelled_at)
        Order.objects.update(created_at=placed_at)
        self.addCleanup(call_command, 'migrate', verbosity=0)
        call_command('migrate', 'orders', '0002', verbosity=0)
        call_command('migrate', 'orders', '0003', verbosity=0)
        self.assertEqual(list(placed.history.values_list('status', 'created_at')), [('placed', placed_at)])
        self.assertEqual(list(cancelled.history.values_list('status', 'created_at')),
                         [('placed', placed_at), ('cancelled', cancelled_at)])
