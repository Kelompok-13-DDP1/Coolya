from django.conf import settings
from django.db import models


class Reminder(models.Model):
    PENDING = "pending"

    STATUS_CHOICES = [
        (PENDING, "Menunggu"),
        ("sent", "Terkirim"),
        ("failed", "Gagal"),
        ("cancelled", "Dibatalkan"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reminders",
    )
    title = models.CharField(max_length=120)
    phone_number = models.CharField(max_length=20)
    remind_at = models.DateTimeField()
    consent = models.BooleanField(default=False)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=PENDING,
    )
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)