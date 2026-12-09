from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import ReminderForm
from .models import Reminder


class ReminderTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="reminder-user",
            password="test-password",
        )
        self.client.force_login(self.user)

    def test_reminder_form_does_not_request_a_phone_number(self):
        self.assertEqual(list(ReminderForm().fields), ["title", "remind_at"])

    def test_creates_a_schedule_without_sending_information(self):
        remind_at = (timezone.now() + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
        response = self.client.post(
            reverse("notifications:create"),
            {"title": "Kumpulkan laporan", "remind_at": remind_at},
        )

        self.assertRedirects(response, reverse("notifications:list"))
        reminder = Reminder.objects.get(user=self.user)
        self.assertEqual(reminder.title, "Kumpulkan laporan")
        self.assertEqual(reminder.status, Reminder.PENDING)
        self.assertContains(
            self.client.get(reverse("notifications:list")),
            "notifikasi otomatis tidak dikirim",
        )
