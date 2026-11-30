from datetime import datetime, timedelta
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from django.core import mail
from django.contrib.auth.tokens import default_token_generator
from django.db import IntegrityError, transaction
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase
from .models import User


class AccountTests(APITestCase):
    password = 'CorrectHorse!Store928'

    def setUp(self):
        self.user = User.objects.create_user(username='alice', email='alice@example.com', password=self.password)

    def test_register_hashes_password_and_ignores_privilege_fields(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'bob', 'email': 'Bob@example.com', 'password': self.password,
            'is_staff': True, 'is_superuser': True}, format='json')
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username='bob')
        self.assertTrue(user.check_password(self.password))
        self.assertFalse(user.is_staff or user.is_superuser)
        self.assertEqual(user.email, 'bob@example.com')
        self.assertNotIn('password', response.data)
        self.assertEqual(self.client.get(reverse('accounts:profile')).status_code, 200)

    def test_registration_rejects_duplicate_email_username_and_weak_password(self):
        for data in [
            {'username': 'bob', 'email': 'ALICE@example.com', 'password': self.password},
            {'username': 'alice', 'email': 'bob@example.com', 'password': self.password},
            {'username': 'bob', 'email': 'bob@example.com', 'password': '123'},
        ]:
            with self.subTest(data=data['username']):
                self.assertEqual(self.client.post(reverse('accounts:register'), data).status_code, 400)

    def test_login_logout_and_inactive_user(self):
        url = reverse('accounts:login')
        self.assertEqual(self.client.post(url, {'username': 'alice', 'password': 'bad'}).status_code, 400)
        self.assertEqual(self.client.post(url, {'username': 'alice', 'password': self.password}).status_code, 200)
        self.assertEqual(self.client.post(reverse('accounts:logout')).status_code, 204)
        self.assertEqual(self.client.get(reverse('accounts:profile')).status_code, 403)
        self.user.is_active = False
        self.user.save()
        self.assertEqual(self.client.post(url, {'username': 'alice', 'password': self.password}).status_code, 400)

    def test_profile_only_updates_safe_fields(self):
        self.client.force_login(self.user)
        response = self.client.patch(reverse('accounts:profile'), {'first_name': 'Alice',
            'username': 'hacked', 'is_staff': True, 'password': 'hacked'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Alice')
        self.assertEqual(self.user.username, 'alice')
        self.assertFalse(self.user.is_staff)
        self.assertTrue(self.user.check_password(self.password))

    def test_profile_cannot_take_another_email(self):
        User.objects.create_user(username='bob', email='bob@example.com')
        self.client.force_login(self.user)
        self.assertEqual(self.client.patch(reverse('accounts:profile'), {'email': 'BOB@example.com'}).status_code, 400)

    def test_password_change_checks_old_password_and_keeps_current_session(self):
        self.client.force_login(self.user)
        url = reverse('accounts:password-change')
        self.assertEqual(self.client.post(url, {'old_password': 'bad', 'new_password': 'BetterStore!Password927'}).status_code, 400)
        self.assertEqual(self.client.post(url, {'old_password': self.password, 'new_password': 'BetterStore!Password927'}).status_code, 200)
        self.assertEqual(self.client.get(reverse('accounts:profile')).status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('BetterStore!Password927'))

    @override_settings(MAILERS={'default': {'BACKEND': 'django.core.mail.backends.locmem.EmailBackend'}})
    def test_password_reset_is_generic_single_use_and_invalidates_old_session(self):
        self.client.force_login(self.user)
        anonymous = APIClient()
        known = anonymous.post(reverse('accounts:password-reset'), {'email': 'alice@example.com'})
        unknown = anonymous.post(reverse('accounts:password-reset'), {'email': 'missing@example.com'})
        self.assertEqual(known.status_code, 200)
        self.assertEqual(known.data, unknown.data)
        self.assertEqual(len(mail.outbox), 1)
        link = mail.outbox[0].body.splitlines()[-1]
        query = parse_qs(urlsplit(link).query)
        data = {'uid': query['uid'][0], 'token': query['token'][0], 'new_password': 'BrandNew!StorePass927'}
        url = reverse('accounts:password-reset-confirm')
        self.assertEqual(anonymous.post(url, {**data, 'token': 'wrong'}).status_code, 400)
        self.assertEqual(anonymous.post(url, data).status_code, 200)
        self.assertEqual(anonymous.post(url, data).status_code, 400)
        self.assertEqual(self.client.get(reverse('accounts:profile')).status_code, 403)

    def test_malformed_reset_uid_is_validation_error(self):
        response = self.client.post(reverse('accounts:password-reset-confirm'), {
            'uid': '!!!', 'token': 'invalid', 'new_password': self.password})
        self.assertEqual(response.status_code, 400)

    def test_csrf_is_required_before_login_registration_and_language_change(self):
        client = APIClient(enforce_csrf_checks=True)
        for name in ['login', 'register', 'language', 'password-reset', 'password-reset-confirm']:
            self.assertEqual(client.post(reverse('accounts:' + name), {}, format='json').status_code, 403)
        response = client.get(reverse('accounts:csrf'))
        response = client.post(reverse('accounts:login'), {'username': 'alice', 'password': self.password},
                               HTTP_X_CSRFTOKEN=response.data['csrfToken'])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(client.post(reverse('accounts:logout')).status_code, 403)
        token = client.cookies['csrftoken'].value
        self.assertEqual(client.post(reverse('accounts:logout'), HTTP_X_CSRFTOKEN=token).status_code, 204)

    def test_language_cookie_overrides_header_and_rejects_unknown_language(self):
        url = reverse('accounts:language')
        self.assertEqual(self.client.get(url, HTTP_ACCEPT_LANGUAGE='es').data['language'], 'es')
        response = self.client.post(url, {'language': 'sl'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Language'], 'sl')
        self.assertEqual(self.client.get(url, HTTP_ACCEPT_LANGUAGE='es').data['language'], 'sl')
        self.assertEqual(self.client.post(url, {'language': 'xx'}).status_code, 400)


    def test_reset_token_expires_after_one_hour(self):
        now = datetime.now()
        with patch.object(default_token_generator, '_now', return_value=now):
            token = default_token_generator.make_token(self.user)
        with patch.object(default_token_generator, '_now', return_value=now + timedelta(hours=1, seconds=1)):
            response = self.client.post(reverse('accounts:password-reset-confirm'), {
                'uid': urlsafe_base64_encode(force_bytes(self.user.pk)), 'token': token,
                'new_password': 'NewStore!Password927'})
        self.assertEqual(response.status_code, 400)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(self.password))

    def test_weak_password_is_rejected_on_change_and_reset(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('accounts:password-change'), {
            'old_password': self.password, 'new_password': '123'})
        self.assertEqual(response.status_code, 400)
        response = self.client.post(reverse('accounts:password-reset-confirm'), {
            'uid': urlsafe_base64_encode(force_bytes(self.user.pk)),
            'token': default_token_generator.make_token(self.user), 'new_password': '123'})
        self.assertEqual(response.status_code, 400)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(self.password))

    def test_database_enforces_nonempty_email_uniqueness(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(username='duplicate', email='ALICE@example.com')
        # Existing/admin accounts without email remain supported.
        User.objects.create_user(username='empty-one')
        User.objects.create_user(username='empty-two')
