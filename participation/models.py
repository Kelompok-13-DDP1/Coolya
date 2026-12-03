
import uuid

from django.conf import settings
from django.db import models


def generate_invite_code():
    return uuid.uuid4().hex[:8].upper()


class Team(models.Model):
    name = models.CharField(max_length=100)
    course_name = models.CharField(max_length=150)
    created_at = models.DateTimeField(auto_now_add=True)
    invite_code = models.CharField(
        max_length=8,
        unique=True,
        default=generate_invite_code
    )
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_teams"
    )

    def __str__(self):
        return f"{self.name} - {self.course_name}"


class TeamMembership(models.Model):
    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name="memberships"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="team_memberships"
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["team", "user"],
                name="unique_team_member"
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.team}"


class Task(models.Model):
    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name="tasks"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_tasks"
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    deadline = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class TaskAssignment(models.Model):
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name="assignments"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="task_assignments"
    )
    status = models.CharField(
        max_length=20,
        choices=[
            ("not_started", "Belum dimulai"),
            ("in_progress", "Sedang dikerjakan"),
            ("completed", "Selesai"),
        ],
        default="not_started"
    )
    progress = models.PositiveSmallIntegerField(
        default=0,
        help_text="Progres pekerjaan dalam persen"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["task", "user"],
                name="unique_task_assignment"
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.task}"


class ActivityLog(models.Model):
    assignment = models.ForeignKey(
        TaskAssignment,
        on_delete=models.CASCADE,
        related_name="activities"
    )
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Aktivitas {self.assignment}"


class Evidence(models.Model):
    activity = models.ForeignKey(
        ActivityLog,
        on_delete=models.CASCADE,
        related_name="evidences"
    )
    file = models.FileField(upload_to="participation/evidence/")
    description = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Bukti {self.activity}"


class ProgressHistory(models.Model):
    assignment = models.ForeignKey(
        TaskAssignment,
        on_delete=models.CASCADE,
        related_name="progress_history"
    )
    progress = models.PositiveSmallIntegerField()
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.assignment} - {self.progress}%"
