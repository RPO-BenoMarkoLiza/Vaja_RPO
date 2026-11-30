from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext as _
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from apps.accounts.models import User
from apps.catalog.models import Product
from .models import CartItem
from .serializers import CartAddSerializer, CartQuantitySerializer, CartSerializer


def lock_cart(user):
    # The user row also serializes edits to an initially empty cart on PostgreSQL.
    User.objects.select_for_update().get(pk=user.pk)


def cart_data(user):
    items = list(CartItem.objects.filter(user=user).select_related('product__category'))
    return CartSerializer({'items': items,
                           'total': sum((item.line_total for item in items), Decimal('0.00')),
                           'currency': 'EUR'}).data


def check_quantity(product, quantity):
    if not product.is_active:
        raise ValidationError({'product_id': _('This product is no longer available.')})
    if quantity > min(product.stock, 999):
        raise ValidationError({'quantity': _('Not enough stock for this quantity.')})


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class CartView(generics.GenericAPIView):
    serializer_class = CartSerializer

    def get(self, request):
        return Response(cart_data(request.user))

    @extend_schema(request=None, responses={204: None})
    @transaction.atomic
    def delete(self, request):
        lock_cart(request.user)
        CartItem.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class CartAddView(generics.GenericAPIView):
    serializer_class = CartAddSerializer

    @extend_schema(responses={200: CartSerializer}, description='Add quantity to this product in your cart; returns the full cart. Stock is reserved only at checkout.')
    @transaction.atomic
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lock_cart(request.user)
        product = get_object_or_404(Product, pk=serializer.validated_data['product_id'], is_active=True)
        item = CartItem.objects.filter(user=request.user, product=product).first()
        quantity = serializer.validated_data['quantity'] + (item.quantity if item else 0)
        check_quantity(product, quantity)
        CartItem.objects.update_or_create(user=request.user, product=product, defaults={'quantity': quantity})
        return Response(cart_data(request.user))


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class CartItemView(generics.GenericAPIView):
    serializer_class = CartQuantitySerializer

    def get_item(self):
        return get_object_or_404(CartItem.objects.select_related('product'),
                                 pk=self.kwargs['pk'], user=self.request.user)

    @extend_schema(responses=CartSerializer, description='Replace the quantity of a cart item. Use DELETE to remove it.')
    @transaction.atomic
    def patch(self, request, pk):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lock_cart(request.user)
        item = self.get_item()
        quantity = serializer.validated_data['quantity']
        check_quantity(item.product, quantity)
        item.quantity = quantity
        item.save(update_fields=['quantity'])
        return Response(cart_data(request.user))

    @extend_schema(request=None, responses={204: None})
    @transaction.atomic
    def delete(self, request, pk):
        lock_cart(request.user)
        self.get_item().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
