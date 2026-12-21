from django.utils.translation import get_language
from rest_framework import serializers

from .models import Category, Product, Review


class TranslatedSerializer(serializers.ModelSerializer):
    def to_representation(self, instance):
        data = super().to_representation(instance)
        language = (get_language() or 'en').split('-')[0]
        for field in ('name', 'description'):
            data[field] = getattr(instance, f'{field}_{language}', '') or data[field]
        return data


class CategorySerializer(TranslatedSerializer):
    class Meta:
        model = Category
        fields = (
            "id",
            "slug",
            "name",
            "description",
            "image",
        )


class ProductSerializer(TranslatedSerializer):
    category = CategorySerializer(read_only=True)
    rating_average = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()

    def get_rating_average(self, obj) -> float | None:
        value = getattr(obj, 'rating_average', None)
        return round(value, 1) if value is not None else None

    def get_review_count(self, obj) -> int:
        return getattr(obj, 'review_count', 0) or 0

    class Meta:
        model = Product
        fields = (
            "id",
            "category",
            "name",
            "description",
            "price",
            "stock",
            "image",
            "rating_average",
            "review_count",
        )


class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = ("id", "product", "author", "rating", "comment", "created_at")
        read_only_fields = ("id", "product", "author", "created_at")

    def get_author(self, obj) -> str:
        # Show only a first name or the part of the email before @, never the full address.
        user = obj.user
        return user.first_name or (user.email or user.username).split('@')[0]