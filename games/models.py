from django.conf import settings
from django.db import models


class TypingScore(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="typing_game_score",
    )
    score = models.PositiveSmallIntegerField(default=0)
    accuracy = models.PositiveSmallIntegerField(default=100)
    errors = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-score", "-accuracy", "user__username")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(accuracy__lte=100),
                name="typing_score_accuracy_at_most_100",
            ),
        ]

    def __str__(self):
        return f"{self.user.username}: {self.score} WPM"
