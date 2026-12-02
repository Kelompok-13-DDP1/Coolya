from django.conf import settings
from django.db import models


class LostFoundItem(models.Model):
    LOST = "lost"
    FOUND = "found"
    KIND_CHOICES = [
        (LOST, "Hilang"),
        (FOUND, "Ditemukan"),
    ]

    OPEN = "open"
    RESOLVED = "resolved"
    STATUS_CHOICES = [
        (OPEN, "Aktif"),
        (RESOLVED, "Selesai"),
    ]

    CATEGORY_CHOICES = [
        ("electronics", "Elektronik"),
        ("documents", "Dokumen & kartu"),
        ("bags", "Tas & dompet"),
        ("keys", "Kunci"),
        ("clothing", "Pakaian & aksesori"),
        ("stationery", "Buku & alat tulis"),
        ("other", "Lainnya"),
    ]

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lost_found_items",
    )
    kind = models.CharField(max_length=10, choices=KIND_CHOICES)
    title = models.CharField(max_length=120)
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="other",
    )
    description = models.TextField()
    location = models.CharField(max_length=150)
    event_date = models.DateField()
    image = models.ImageField(upload_to="lost_found/", blank=True)
    contact = models.CharField(max_length=100)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=OPEN,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "barang lost & found"
        verbose_name_plural = "barang lost & found"

    def __str__(self):
        return f"{self.get_kind_display()}: {self.title}"

    @property
    def is_resolved(self):
        return self.status == self.RESOLVED