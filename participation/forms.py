
from django import forms
from .models import Team


class TeamForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ["name", "course_name", "description"]

        labels = {
            "name": "Nama Kelompok",
            "course_name": "Mata Kuliah",
            "description": "Deskripsi Kelompok",
        }

        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "Contoh: Kelompok 13"
            }),
            "course_name": forms.TextInput(attrs={
                "placeholder": "Contoh: Dasar-Dasar Pemrograman"
            }),
            "description": forms.Textarea(attrs={
                "placeholder": "Ceritakan sedikit tentang kelompokmu",
                "rows": 3,
            }),
        }
