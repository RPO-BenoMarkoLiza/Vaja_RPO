from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404
from django.utils import timezone, translation
from django.utils.translation import gettext as _
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from apps.cart.models import CartItem
from apps.accounts.models import User
from apps.catalog.models import Product
from .models import Order, OrderItem
from .serializers import CheckoutSerializer, OrderSerializer


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class OrderListCreateView(generics.GenericAPIView):
    serializer_class = OrderSerializer

    @extend_schema(responses=OrderSerializer(many=True))
    def get(self, request):
        orders = Order.objects.filter(user=request.user).prefetch_related('items')
        return Response(OrderSerializer(orders, many=True).data)

    @extend_schema(request=CheckoutSerializer, responses={201: OrderSerializer},
                   description='Place an order from your entire cart using current prices. Atomically deducts stock and clears the cart. No payment is collected.')
    @transaction.atomic
    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        User.objects.select_for_update().get(pk=request.user.pk)
        items = list(CartItem.objects.filter(user=request.user).order_by('product_id'))
        if not items:
            raise ValidationError({'detail': _('Your cart is empty.')})
        order = Order.objects.create(user=request.user, **serializer.validated_data)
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
        CartItem.objects.filter(user=request.user).delete()
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items')


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class OrderCancelView(generics.GenericAPIView):
    serializer_class = OrderSerializer

    @extend_schema(request=None, responses=OrderSerializer,
                   description='Cancel your placed order and restore stock once. Repeated cancellation returns the cancelled order without adding stock again.')
    @transaction.atomic
    def post(self, request, pk):
        order = get_object_or_404(Order.objects.select_for_update(), pk=pk, user=request.user)
        changed = Order.objects.filter(pk=order.pk, status=Order.Status.PLACED).update(
            status=Order.Status.CANCELLED, cancelled_at=timezone.now())
        if changed:
            for item in order.items.order_by('product_id'):
                Product.objects.filter(pk=item.product_id).update(stock=F('stock') + item.quantity)
        order.refresh_from_db()
        return Response(OrderSerializer(order).data)
