from drf_spectacular.utils import extend_schema, OpenApiParameter
from django.utils.translation import gettext_lazy as _
from rest_framework import generics, filters
from rest_framework.permissions import AllowAny
from rest_framework.exceptions import ValidationError

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


@extend_schema(
    parameters=[
        OpenApiParameter(
            name="category",
            type=int,
            location=OpenApiParameter.QUERY,
            description="Filter products by category ID.",
            required=False,
        ),
    ],
)
class ProductListView(generics.ListAPIView):
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description', 'name_en', 'name_es', 'name_sl',
                     'description_en', 'description_es', 'description_sl']
    ordering_fields = ['name', 'price', 'created_at']
    ordering = ['id']
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Product.objects.filter(
            is_active=True
        ).select_related("category").order_by("id")

        category = self.request.query_params.get("category")

        if category is not None:
            try:
                category_id = int(category)

                if category_id <= 0:
                    raise ValueError

            except ValueError:
                raise ValidationError({
                    "category": _("Must be a positive integer.")
                })

            queryset = queryset.filter(category_id=category_id)

        return queryset


class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.filter(
        is_active=True
    ).select_related("category")

    serializer_class = ProductSerializer
    permission_classes = [AllowAny]