from drf_spectacular.utils import extend_schema, OpenApiParameter
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from rest_framework import generics, filters
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.exceptions import ValidationError

from .models import Category, Product, Review
from .serializers import CategorySerializer, ProductSerializer, ReviewSerializer


def products_with_ratings():
    return Product.objects.filter(is_active=True).select_related("category").annotate(
        rating_average=Avg("reviews__rating"), review_count=Count("reviews"))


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
        OpenApiParameter(
            name="category_slug",
            type=str,
            location=OpenApiParameter.QUERY,
            description="Filter products by category slug, e.g. nogomet.",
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
        queryset = products_with_ratings().order_by("id")

        category_slug = self.request.query_params.get("category_slug")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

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
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return products_with_ratings()


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER, required=True,
                                 description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST'],
)
class ProductReviewListView(generics.ListCreateAPIView):
    """Public list of a product's reviews; logged-in users may add one review per product."""
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_product(self):
        return get_object_or_404(Product, pk=self.kwargs["pk"], is_active=True)

    def get_queryset(self):
        return Review.objects.filter(product=self.get_product()).select_related("user")

    def perform_create(self, serializer):
        product = self.get_product()
        if Review.objects.filter(product=product, user=self.request.user).exists():
            raise ValidationError({"detail": _("You have already reviewed this product.")})
        serializer.save(product=product, user=self.request.user)