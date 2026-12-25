from django.utils import timezone
from django.utils.translation import gettext as _
from rest_framework import serializers
from .models import Order, OrderItem, OrderStatusEvent, Payment
from .payment_gateway import TEST_CARDS


class OrderItemSerializer(serializers.ModelSerializer):
    line_total = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'product_name', 'unit_price', 'quantity', 'line_total')
        read_only_fields = fields


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ('status', 'amount', 'card_last4', 'created_at')
        read_only_fields = fields


class OrderStatusEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderStatusEvent
        fields = ('status', 'created_at')
        read_only_fields = fields


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    history = OrderStatusEventSerializer(many=True, read_only=True)
    total = serializers.DecimalField(max_digits=16, decimal_places=2, read_only=True)
    currency = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ('id', 'status', 'payment_method', 'payment_status', 'full_name', 'address', 'city', 'postal_code', 'country',
                  'created_at', 'cancelled_at', 'items', 'payments', 'history', 'total', 'currency')
        read_only_fields = fields

    def get_currency(self, obj) -> str:
        return 'EUR'


class CheckoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ('full_name', 'address', 'city', 'postal_code', 'country', 'payment_method')
        extra_kwargs = {'payment_method': {'default': Order.PaymentMethod.CASH_ON_DELIVERY}}


class CardPaymentSerializer(serializers.Serializer):
    card_number = serializers.CharField(write_only=True)
    expiry = serializers.RegexField(r'^(0[1-9]|1[0-2])/[0-9]{2}$', write_only=True, help_text='MM/YY')
    cvc = serializers.RegexField(r'^[0-9]{3}$', write_only=True)

    def validate_card_number(self, value):
        value = value.replace(' ', '')
        if value not in TEST_CARDS:
            raise serializers.ValidationError(_('Use one of the test cards. Real cards are not accepted.'))
        return value

    def validate_expiry(self, value):
        month, year = value.split('/')
        today = timezone.localdate()
        # A card is valid until the last day of its expiry month.
        if (2000 + int(year), int(month)) < (today.year, today.month):
            raise serializers.ValidationError(_('This card has expired.'))
        return value
