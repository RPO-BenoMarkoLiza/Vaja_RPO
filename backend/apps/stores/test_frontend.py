from django.test import TestCase, override_settings


@override_settings(SERVE_FRONTEND=True)
class FrontendServingTests(TestCase):
    """Django serves the static frontend on the same origin as the API in development."""

    def test_index_and_pages_are_served(self):
        self.assertContains(self.client.get('/'), 'ESport')
        self.assertContains(self.client.get('/pages/izdelki.html'), 'izdelki-seznam')

    def test_api_routes_are_not_shadowed(self):
        self.assertEqual(self.client.get('/api/categories/').status_code, 200)
        self.assertEqual(self.client.get('/api/not-there/').status_code, 404)
