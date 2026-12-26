from django.db import transaction
from django.db.models import F
from django.utils import timezone, translation
from django.utils.translation import gettext as _
from rest_framework.exceptions import ValidationError

from apps.accounts.models import User
from apps.cart.models import CartItem
from apps.catalog.models import Product
from .models import Order, OrderItem, Payment
from .payment_gateway import charge_card


@transaction.atomic
def place_order(user, address, payment_method):
    User.objects.select_for_update().get(pk=user.pk)
    items = list(CartItem.objects.filter(user=user).order_by('product_id'))
    if not items:
        raise ValidationError({'detail': _('Your cart is empty.')})
    order = Order.objects.create(user=user, payment_method=payment_method, **address)
    language = (translation.get_language() or 'en').split('-')[0]
    for item in items:
        product = Product.objects.select_for_update().get(pk=item.product_id)
        # Conditional UPDATE also prevents negative stock on SQLite, where
        # select_for_update is a no-op. Any failure rolls back the whole order.
        updated = Product.objects.filter(pk=product.pk, is_active=True,
                                         stock__gte=item.quantity).update(stock=F('stock') - item.quantity)
        if not updated:
            raise ValidationError({'detail': _('A product is unavailable or has insufficient stock.'),
                                   'product_id': product.pk})
        OrderItem.objects.create(order=order, product=product,
            product_name=getattr(product, f'name_{language}', '') or product.name,
            unit_price=product.price, quantity=item.quantity)
    CartItem.objects.filter(user=user).delete()
    return order


@transaction.atomic
def pay_order(order, card_number):
    """Charge the order total. Return None when paid, otherwise the reason for the decline.

    A decline is returned, not raised: an exception would roll back its Payment row.
    """
    Order.objects.select_for_update().get(pk=order.pk)
    payable = Order.objects.filter(pk=order.pk, status=Order.Status.PLACED,
                                   payment_method=Order.PaymentMethod.CARD,
                                   payment_status=Order.PaymentStatus.PENDING)
    not_payable = ValidationError({'detail': _('This order cannot be paid by card.')})
    if not payable.exists():
        raise not_payable
    decline_reason = charge_card(card_number)
    # The conditional UPDATE prevents a double payment where select_for_update is a no-op.
    if decline_reason is None and not payable.update(payment_status=Order.PaymentStatus.PAID):
        raise not_payable
    Payment.objects.create(
        order=order, amount=order.total, card_last4=card_number[-4:],
        status=Payment.Status.SUCCEEDED if decline_reason is None else Payment.Status.DECLINED)
    order.refresh_from_db()
    return decline_reason


@transaction.atomic
def cancel_order(order):
    """Cancel a placed order, restore its stock and refund it. A cancelled order stays as it is."""
    Order.objects.select_for_update().get(pk=order.pk)
    changed = Order.objects.filter(pk=order.pk, status=Order.Status.PLACED).update(
        status=Order.Status.CANCELLED, cancelled_at=timezone.now())
    order.refresh_from_db()
    if order.status != Order.Status.CANCELLED:
        raise ValidationError({'detail': _('This order can no longer be cancelled.')})
    if changed:
        for item in order.items.order_by('product_id'):
            Product.objects.filter(pk=item.product_id).update(stock=F('stock') + item.quantity)
        if order.payment_status == Order.PaymentStatus.PAID:
            paid = order.payments.get(status=Payment.Status.SUCCEEDED)
            Payment.objects.create(order=order, status=Payment.Status.REFUNDED,
                                   amount=paid.amount, card_last4=paid.card_last4)
            order.payment_status = Order.PaymentStatus.REFUNDED
            order.save(update_fields=['payment_status'])
