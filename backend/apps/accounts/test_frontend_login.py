from django.urls import reverse
from rest_framework.test import APITestCase

from .models import User


class EmailOnlyAccountTests(APITestCase):
    """The frontend forms only ask for an email address and a password."""
    password = 'Correct-Horse-2026'

    def test_register_without_username_uses_email(self):
        response = self.client.post(reverse('accounts:register'),
                                    {'email': 'Ana@Example.com', 'password': self.password})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['username'], 'ana@example.com')
        again = self.client.post(reverse('accounts:register'),
                                 {'email': 'ana@example.com', 'password': self.password})
        self.assertEqual(again.status_code, 400)

    def test_login_with_email(self):
        User.objects.create_user(username='ana', email='ana@example.com', password=self.password)
        url = reverse('accounts:login')
        self.assertEqual(self.client.post(url, {'email': 'ANA@example.com', 'password': self.password}).status_code, 200)
        self.client.logout()
        self.assertEqual(self.client.post(url, {'username': 'ana@example.com', 'password': self.password}).status_code, 200)
        self.assertEqual(self.client.post(url, {'email': 'ana@example.com', 'password': 'wrong'}).status_code, 400)
        self.assertEqual(self.client.post(url, {'password': self.password}).status_code, 400)

    def test_profile_delivery_fields(self):
        user = User.objects.create_user(username='ana', email='ana@example.com')
        self.client.force_authenticate(user)
        url = reverse('accounts:profile')
        ok = self.client.patch(url, {'address': 'Glavni trg 1', 'postal_code': '8000', 'city': 'Novo mesto',
                                     'phone': '040123456'}, format='json')
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.data['city'], 'Novo mesto')
        self.assertEqual(self.client.patch(url, {'postal_code': '80'}, format='json').status_code, 400)
