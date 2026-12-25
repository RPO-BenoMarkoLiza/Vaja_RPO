from django.db import transaction
from django.db.models import F
from django.utils import timezone, translation
from django.utils.translation import gettext as _
from rest_framework.exceptions import ValidationError

from apps.accounts.models import User
from apps.cart.models import CartItem
from apps.catalog.models import Product
from .models import Order, OrderItem, OrderStatusEvent, Payment
from .payment_gateway import charge_card

# Forward step -> the status the order must have before it.
PREVIOUS_STATUS = {
    Order.Status.PROCESSING: Order.Status.PLACED,
    Order.Status.SHIPPED: Order.Status.PROCESSING,
    Order.Status.DELIVERED: Order.Status.SHIPPED,
}


@transaction.atomic
def place_order(user, address, payment_method):
    User.objects.select_for_update().get(pk=user.pk)
    items = list(CartItem.objects.filter(user=user).order_by('product_id'))
    if not items:
        raise ValidationError({'detail': _('Your cart is empty.')})
    order = Order.objects.create(user=user, payment_method=payment_method, **address)
    OrderStatusEvent.objects.create(order=order, status=order.status, changed_by=user)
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
def advance_order(order, status, user):
    """Move the order one step forward to `status`. Raise when the order is not at the step before it."""
    Order.objects.select_for_update().get(pk=order.pk)
    ready = Order.objects.filter(pk=order.pk, status=PREVIOUS_STATUS[status])
    if status == Order.Status.PROCESSING and ready.filter(
            payment_method=Order.PaymentMethod.CARD, payment_status=Order.PaymentStatus.PENDING).exists():
        raise ValidationError({'detail': _('This order has not been paid yet.')})
    # The conditional UPDATE prevents a repeated step where select_for_update is a no-op.
    if not ready.update(status=status):
        raise ValidationError({'detail': _('This step does not follow the current status of the order.')})
    order.refresh_from_db()
    OrderStatusEvent.objects.create(order=order, status=status, changed_by=user)
    if status == Order.Status.DELIVERED and order.payment_method == Order.PaymentMethod.CASH_ON_DELIVERY:
        Payment.objects.create(order=order, status=Payment.Status.SUCCEEDED, amount=order.total)
        order.payment_status = Order.PaymentStatus.PAID
        order.save(update_fields=['payment_status'])


@transaction.atomic
def cancel_order(order, staff_user=None):
    """Cancel the order, restore its stock and refund it. A cancelled order stays as it is.

    A customer can cancel only a placed order. Pass `staff_user` to cancel an order in processing too.
    """
    cancellable = [Order.Status.PLACED]
    if staff_user:
        cancellable.append(Order.Status.PROCESSING)
    Order.objects.select_for_update().get(pk=order.pk)
    changed = Order.objects.filter(pk=order.pk, status__in=cancellable).update(
        status=Order.Status.CANCELLED, cancelled_at=timezone.now())
    order.refresh_from_db()
    if order.status != Order.Status.CANCELLED:
        raise ValidationError({'detail': _('This order can no longer be cancelled.')})
    if changed:
        OrderStatusEvent.objects.create(order=order, status=order.status, created_at=order.cancelled_at,
                                        changed_by=staff_user or order.user)
        for item in order.items.order_by('product_id'):
            Product.objects.filter(pk=item.product_id).update(stock=F('stock') + item.quantity)
        if order.payment_status == Order.PaymentStatus.PAID:
            paid = order.payments.get(status=Payment.Status.SUCCEEDED)
            Payment.objects.create(order=order, status=Payment.Status.REFUNDED,
                                   amount=paid.amount, card_last4=paid.card_last4)
            order.payment_status = Order.PaymentStatus.REFUNDED
            order.save(update_fields=['payment_status'])
