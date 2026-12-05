
from django import forms
from .models import Team, Task, TeamMembership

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


class JoinTeamForm(forms.Form):
    invite_code = forms.CharField(
        max_length=8,
        label="Kode Undangan",
        widget=forms.TextInput(attrs={
            "placeholder": "Masukkan kode undangan"
        })
    )

    def clean_invite_code(self):
        code = self.cleaned_data["invite_code"].strip().upper()

        team = Team.objects.filter(
            invite_code=code
        ).first()

        if not team:
            raise forms.ValidationError(
                "Kode undangan tidak ditemukan."
            )

        return team

class TaskForm(forms.ModelForm):
    assignees = forms.ModelMultipleChoiceField(
        queryset=TeamMembership.objects.none(),
        label="Anggota yang bertanggung jawab",
        widget=forms.CheckboxSelectMultiple,
        required=True
    )

    class Meta:
        model = Task
        fields = ["title", "description", "deadline"]

        labels = {
            "title": "Judul Tugas",
            "description": "Deskripsi Tugas",
            "deadline": "Deadline",
        }

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Contoh: Membuat halaman login"
            }),
            "description": forms.Textarea(attrs={
                "placeholder": "Jelaskan tugas yang harus dikerjakan",
                "rows": 3,
            }),
            "deadline": forms.DateTimeInput(attrs={
                "type": "datetime-local"
            }),
        }

    def __init__(self, *args, team=None, **kwargs):
        super().__init__(*args, **kwargs)

        if team:
            self.fields["assignees"].queryset = (
                TeamMembership.objects.filter(team=team)
            )


class ProgressUpdateForm(forms.Form):
    progress = forms.IntegerField(min_value=0, max_value=100, label="Progres")
    note = forms.CharField(
        required=False,
        max_length=1000,
        label="Catatan perkembangan",
        widget=forms.Textarea(attrs={"rows": 2}),
    )
    evidence_file = forms.FileField(required=False, label="File evidence")
    evidence_description = forms.CharField(
        required=False,
        max_length=255,
        label="Keterangan evidence",
    )

    def clean_evidence_file(self):
        evidence_file = self.cleaned_data.get("evidence_file")
        if evidence_file and evidence_file.size > 10 * 1024 * 1024:
            raise forms.ValidationError("Ukuran file evidence maksimal 10 MB.")
        return evidence_file
