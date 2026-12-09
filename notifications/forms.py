from django import forms
from django.utils import timezone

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
        fields = ["title", "remind_at"]
        labels = {
            "title": "Isi pengingat",
        }
        help_texts = {
            "title": "Tulis hal yang ingin kamu ingat.",
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("Isi pesan pengingat tidak boleh kosong.")
        return title

    def clean_remind_at(self):
        remind_at = self.cleaned_data["remind_at"]
        if remind_at <= timezone.now():
            raise forms.ValidationError("Pilih waktu yang masih akan datang.")
        return remind_at
