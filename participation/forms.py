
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


from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError


class AddMemberForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        label="Username anggota",
        widget=forms.TextInput(attrs={
            "placeholder": "Masukkan username teman"
        })
    )

    def __init__(self, *args, team=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.team = team

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        User = get_user_model()

        user = User.objects.filter(
            username__iexact=username
        ).first()

        if not user:
            raise ValidationError("Username tidak ditemukan.")

        if self.team.memberships.filter(user=user).exists():
            raise ValidationError("Pengguna sudah menjadi anggota kelompok.")

        return user