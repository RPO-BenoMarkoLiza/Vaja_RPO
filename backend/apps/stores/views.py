from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics
from rest_framework.permissions import AllowAny

from .models import Store
from .serializers import StoreSerializer


@extend_schema(parameters=[OpenApiParameter('city', str, OpenApiParameter.QUERY, required=False,
                                            description='Filter stores by city (case-insensitive).')])
class StoreListView(generics.ListAPIView):
    serializer_class = StoreSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Store.objects.filter(is_active=True)
        city = self.request.query_params.get('city')
        if city:
            queryset = queryset.filter(city__iexact=city)
        return queryset


class StoreDetailView(generics.RetrieveAPIView):
    queryset = Store.objects.filter(is_active=True)
    serializer_class = StoreSerializer
    permission_classes = [AllowAny]
