
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db import transaction

from .models import Team, TeamMembership
from .forms import TeamForm


@login_required
def dashboard(request):
    teams = Team.objects.filter(
        memberships__user=request.user
    ).distinct()

    return render(
        request,
        "participation/dashboard.html",
        {"teams": teams}
    )


@login_required
@transaction.atomic
def create_team(request):
    if request.method == "POST":
        form = TeamForm(request.POST)

        if form.is_valid():
            team = form.save(commit=False)
            team.created_by = request.user
            team.save()

            TeamMembership.objects.create(
                team=team,
                user=request.user
            )

            return redirect("participation:dashboard")

    else:
        form = TeamForm()

    return render(
        request,
        "participation/create_team.html",
        {"form": form}
    )