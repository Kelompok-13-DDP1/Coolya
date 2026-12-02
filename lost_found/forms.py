from django import forms
from django.core.files.uploadedfile import UploadedFile
from django.utils import timezone

from .models import LostFoundItem

MAX_IMAGE_SIZE = 3 * 1024 * 1024  # 3 MB


class LostFoundItemForm(forms.ModelForm):
    event_date = forms.DateField(
        label="Tanggal kejadian",
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(
            format="%Y-%m-%d",
            attrs={"type": "date"},
        ),
    )

    class Meta:
        model = LostFoundItem
        fields = [
            "kind",
            "title",
            "category",
            "description",
            "location",
            "event_date",
            "image",
            "contact",
        ]
        labels = {
            "kind": "Jenis laporan",
            "title": "Nama barang",
            "category": "Kategori",
            "description": "Ciri-ciri barang",
            "location": "Lokasi hilang / ditemukan",
            "image": "Foto barang (opsional)",
            "contact": "Kontak yang bisa dihubungi",
        }
        help_texts = {
            "description": "Tulis warna, merek, ciri khusus, atau isi barang. "
            "Jangan cantumkan data yang terlalu pribadi.",
            "image": "Format JPG atau PNG, maksimal 3 MB.",
            "contact": "Misalnya nomor WhatsApp atau ID Line. "
            "Hanya terlihat oleh pengguna yang sudah masuk.",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("Nama barang tidak boleh kosong.")
        return title

    def clean_location(self):
        location = self.cleaned_data["location"].strip()
        if not location:
            raise forms.ValidationError("Lokasi tidak boleh kosong.")
        return location

    def clean_contact(self):
        contact = self.cleaned_data["contact"].strip()
        if not contact:
            raise forms.ValidationError("Kontak tidak boleh kosong.")
        return contact

    def clean_event_date(self):
        event_date = self.cleaned_data["event_date"]
        if event_date > timezone.localdate():
            raise forms.ValidationError("Tanggal kejadian tidak boleh di masa depan.")
        return event_date

    def clean_image(self):
        image = self.cleaned_data.get("image")
        # Hanya periksa file yang baru diunggah, bukan file lama di storage.
        if isinstance(image, UploadedFile) and image.size > MAX_IMAGE_SIZE:
            raise forms.ValidationError("Ukuran foto maksimal 3 MB.")
        return image