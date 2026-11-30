from django import forms
from .models import Reminder


class ReminderForm(forms.ModelForm):
    remind_at = forms.DateTimeField(
        label="Tanggal dan waktu pengingat",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            format="%Y-%m-%dT%H:%M",
            attrs={"type": "datetime-local"},
        ),
    )

    class Meta:
        model = Reminder
        fields = ["title", "phone_number", "remind_at", "consent"]
        labels = {
            "title": "Nama pengingat",
            "phone_number": "Nomor WhatsApp",
            "consent": "Saya setuju menerima pengingat ini melalui WhatsApp",
        }
        help_texts = {
            "phone_number": "Contoh format: +6281234567890",
        }

    def clean_consent(self):
        consent = self.cleaned_data.get("consent")

        if not consent:
            raise forms.ValidationError(
                "Persetujuan diperlukan sebelum pengingat bisa dibuat."
            )

        return consent