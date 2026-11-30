from django.utils.translation import get_language
from rest_framework import serializers

from .models import Category, Product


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
            "name",
            "description",
        )


class ProductSerializer(TranslatedSerializer):
    category = CategorySerializer(read_only=True)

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
        )