from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, status
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response

from apps.accounts.serializers import DetailSerializer
from .models import Order
from .serializers import CardPaymentSerializer, CheckoutSerializer, OrderSerializer
from .services import cancel_order, pay_order, place_order


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class OrderListCreateView(generics.GenericAPIView):
    serializer_class = OrderSerializer

    @extend_schema(responses=OrderSerializer(many=True))
    def get(self, request):
        orders = Order.objects.filter(user=request.user).prefetch_related('items', 'payments', 'history')
        return Response(OrderSerializer(orders, many=True).data)

    @extend_schema(request=CheckoutSerializer, responses={201: OrderSerializer},
                   description='Place an order from your entire cart using current prices. Atomically deducts stock and clears the cart. Pay a card order afterwards at /api/orders/{id}/pay/.')
    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        address = dict(serializer.validated_data)
        order = place_order(request.user, address, address.pop('payment_method'))
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items', 'payments', 'history')


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class OrderCancelView(generics.GenericAPIView):
    serializer_class = OrderSerializer

    @extend_schema(request=None, responses=OrderSerializer,
                   description='Cancel your placed order, restore stock once and refund a paid order. Repeated cancellation returns the cancelled order without adding stock or a refund again.')
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk, user=request.user)
        cancel_order(order)
        return Response(OrderSerializer(order).data)


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class OrderPayView(generics.GenericAPIView):
    serializer_class = CardPaymentSerializer
    # The browsable API would echo the card number and CVC in its form.
    renderer_classes = [JSONRenderer]

    @extend_schema(responses={200: OrderSerializer, 402: DetailSerializer},
                   description='Pay your placed card order with a test card; real cards are rejected. A declined card returns 402 and the payment can be retried.')
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk, user=request.user)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        decline_reason = pay_order(order, serializer.validated_data['card_number'])
        if decline_reason is not None:
            return Response({'detail': decline_reason}, status=status.HTTP_402_PAYMENT_REQUIRED)
        return Response(OrderSerializer(order).data)
