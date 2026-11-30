from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    line_total = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'product_name', 'unit_price', 'quantity', 'line_total')
        read_only_fields = fields


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total = serializers.DecimalField(max_digits=16, decimal_places=2, read_only=True)
    currency = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ('id', 'status', 'full_name', 'address', 'city', 'postal_code', 'country',
                  'created_at', 'cancelled_at', 'items', 'total', 'currency')
        read_only_fields = fields

    def get_currency(self, obj) -> str:
        return 'EUR'


class CheckoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ('full_name', 'address', 'city', 'postal_code', 'country')
