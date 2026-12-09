from django.conf import settings
from django.db import models


class Reminder(models.Model):
    PENDING = "pending"
    CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (PENDING, "Aktif"),
        (CANCELLED, "Dibatalkan"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reminders",
    )
    title = models.CharField(max_length=120)
    remind_at = models.DateTimeField()
    status = models.CharField(
        max_length=12,
        choices=STATUS_CHOICES,
        default=PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["remind_at"]
        indexes = [models.Index(fields=["status", "remind_at"])]

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"
