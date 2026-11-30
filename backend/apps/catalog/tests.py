from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Category, Product


class CatalogTests(APITestCase):

    def setUp(self):
        self.football = Category.objects.create(
            name="Nogomet"
        )

        self.basketball = Category.objects.create(
            name="Košarka"
        )

        self.product = Product.objects.create(
            category=self.football,
            name="Nogometna žoga",
            description="Žoga za nogomet.",
            price=Decimal("24.99"),
            stock=30,
        )

        self.inactive_product = Product.objects.create(
            category=self.football,
            name="Skriti izdelek",
            price=Decimal("19.99"),
            is_active=False,
        )

    def test_category_list(self):
        response = self.client.get(
            reverse("catalog:category-list")
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_product_list(self):
        response = self.client.get(
            reverse("catalog:product-list")
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.product.id)

    def test_product_detail(self):
        response = self.client.get(
            reverse("catalog:product-detail", args=[self.product.id])
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], self.product.name)
        self.assertEqual(response.data["price"], "24.99")

    def test_inactive_product_detail(self):
        response = self.client.get(
            reverse(
                "catalog:product-detail",
                args=[self.inactive_product.id],
            )
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_filter_by_category(self):
        response = self.client.get(
            reverse("catalog:product-list"),
            {"category": self.football.id},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_empty_category(self):
        response = self.client.get(
            reverse("catalog:product-list"),
            {"category": self.basketball.id},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_invalid_category(self):
        response = self.client.get(
            reverse("catalog:product-list"),
            {"category": "abc"},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_product_not_found(self):
        response = self.client.get(
            reverse("catalog:product-detail", args=[99999])
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_search_and_price_ordering_preserve_array_response(self):
        expensive = Product.objects.create(category=self.football, name='Premium', price='99.00', stock=1)
        url = reverse('catalog:product-list')
        response = self.client.get(url, {'search': 'Nogometna'})
        self.assertEqual([item['id'] for item in response.data], [self.product.pk])
        response = self.client.get(url, {'ordering': '-price'})
        self.assertEqual(response.data[0]['id'], expensive.pk)

    def test_translated_catalog_and_fallback(self):
        self.product.name_es = 'Pelota'
        self.product.name_sl = 'Žoga'
        self.product.name_en = 'Ball'
        self.product.save()
        url = reverse('catalog:product-detail', args=[self.product.pk])
        for code, expected in [('en', 'Ball'), ('es', 'Pelota'), ('sl', 'Žoga')]:
            response = self.client.get(url, HTTP_ACCEPT_LANGUAGE=code)
            self.assertEqual(response.data['name'], expected)
            self.assertEqual(response.data['description'], self.product.description)
            self.assertEqual(response['Content-Language'], code)
        response = self.client.get(reverse('catalog:product-list'), {'search': 'Pelota'})
        self.assertEqual(len(response.data), 1)

    def test_custom_validation_messages_are_translated(self):
        url = reverse('catalog:product-list')
        es = self.client.get(url, {'category': 0}, HTTP_ACCEPT_LANGUAGE='es')
        sl = self.client.get(url, {'category': 0}, HTTP_ACCEPT_LANGUAGE='sl')
        self.assertEqual(str(es.data['category']), 'Debe ser un entero positivo.')
        self.assertEqual(str(sl.data['category']), 'Vrednost mora biti pozitivno celo število.')
