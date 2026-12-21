from decimal import Decimal

from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from apps.accounts.models import User

from .models import Category, Product, Review


class ReviewAndSlugTests(APITestCase):
    def setUp(self):
        self.football = Category.objects.create(name='Nogomet', slug='nogomet', image='/marko-slike/nogomet.jpg')
        self.running = Category.objects.create(name='Tek', slug='tek')
        self.ball = Product.objects.create(category=self.football, name='Žoga', description='d',
                                           price=Decimal('24.99'), stock=3, image='/marko-slike/nogomet.jpg')
        Product.objects.create(category=self.running, name='Copati', description='d', price=Decimal('69.99'))
        self.user = User.objects.create_user(username='ana', email='ana@example.com', password='x')
        self.url = reverse('catalog:product-reviews', args=[self.ball.pk])

    def test_filter_by_category_slug_and_relative_image(self):
        response = self.client.get(reverse('catalog:product-list'), {'category_slug': 'nogomet'})
        self.assertEqual([p['name'] for p in response.data], ['Žoga'])
        self.assertEqual(response.data[0]['image'], '/marko-slike/nogomet.jpg')
        self.assertEqual(response.data[0]['category']['slug'], 'nogomet')

    def test_reviews_are_public_and_update_product_rating(self):
        other = User.objects.create_user(username='bob', email='bob@example.com')
        Review.objects.create(product=self.ball, user=self.user, rating=5, comment='Super')
        Review.objects.create(product=self.ball, user=other, rating=4)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)
        self.assertNotIn('ana@example.com', str(response.data))
        detail = self.client.get(reverse('catalog:product-detail', args=[self.ball.pk])).data
        self.assertEqual((detail['rating_average'], detail['review_count']), (4.5, 2))

    def test_only_logged_in_users_review_once_with_valid_rating(self):
        self.assertEqual(self.client.post(self.url, {'rating': 5}).status_code, 403)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.post(self.url, {'rating': 6}).status_code, 400)
        self.assertEqual(self.client.post(self.url, {'rating': 4, 'comment': 'Dobro'}).status_code, 201)
        self.assertEqual(self.client.post(self.url, {'rating': 3}).status_code, 400)
        self.assertEqual(Review.objects.get().user, self.user)

    def test_review_post_requires_csrf(self):
        client = APIClient(enforce_csrf_checks=True)
        client.login(username='ana', password='x')
        self.assertEqual(client.post(self.url, {'rating': 5}).status_code, 403)
