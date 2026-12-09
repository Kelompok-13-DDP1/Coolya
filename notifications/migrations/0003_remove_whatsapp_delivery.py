from django.db import migrations, models


def mark_undelivered_reminders_cancelled(apps, schema_editor):
    Reminder = apps.get_model("notifications", "Reminder")
    Reminder.objects.exclude(status__in=["pending", "cancelled"]).update(
        status="cancelled"
    )


class Migration(migrations.Migration):

    dependencies = [
        ("notifications", "0002_alter_reminder_options_reminder_last_error_and_more"),
    ]

    operations = [
        migrations.RunPython(
            mark_undelivered_reminders_cancelled,
            migrations.RunPython.noop,
        ),
        migrations.RemoveField(
            model_name="reminder",
            name="phone_number",
        ),
        migrations.RemoveField(
            model_name="reminder",
            name="consent",
        ),
        migrations.RemoveField(
            model_name="reminder",
            name="sent_at",
        ),
        migrations.RemoveField(
            model_name="reminder",
            name="provider_message_id",
        ),
        migrations.RemoveField(
            model_name="reminder",
            name="last_error",
        ),
        migrations.AlterField(
            model_name="reminder",
            name="status",
            field=models.CharField(
                choices=[("pending", "Aktif"), ("cancelled", "Dibatalkan")],
                default="pending",
                max_length=12,
            ),
        ),
    ]
