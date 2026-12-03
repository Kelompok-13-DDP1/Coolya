from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class DashboardTests(TestCase):
    def test_dashboard_loads_its_stylesheet_for_authenticated_user(self):
        user = get_user_model().objects.create_user(
            username="pemain",
            password="test-password",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("participation:dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "/static/participation/css/dashboard.css?v=2")
