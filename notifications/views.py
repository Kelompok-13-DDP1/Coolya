from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ReminderForm
from .models import Reminder


@login_required
def reminder_list(request):
    reminders = Reminder.objects.filter(
        user=request.user
    ).order_by("remind_at")

    return render(
        request,
        "notifications/reminder_list.html",
        {"reminders": reminders},
    )


@login_required
def reminder_create(request):
    if request.method == "POST":
        form = ReminderForm(request.POST)

        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.user = request.user
            reminder.save()

            return redirect("notifications:list")
    else:
        form = ReminderForm()

    return render(
        request,
        "notifications/reminder_form.html",
        {"form": form},
    )