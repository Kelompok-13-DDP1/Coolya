from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction

from .models import Team, TeamMembership, Task, TaskAssignment
from .forms import TeamForm, AddMemberForm, JoinTeamForm, TaskForm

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


@login_required
def add_member(request, team_id):
    team = get_object_or_404(Team, id=team_id)

    # Hanya pembuat kelompok yang boleh menambahkan anggota
    if team.created_by != request.user:
        raise PermissionDenied

    if request.method == "POST":
        form = AddMemberForm(request.POST, team=team)

        if form.is_valid():
            user = form.cleaned_data["username"]

            TeamMembership.objects.create(
                team=team,
                user=user
            )

            return redirect("participation:dashboard")

    else:
        form = AddMemberForm(team=team)

    return render(
        request,
        "participation/add_member.html",
        {
            "form": form,
            "team": team
        }
    )


@login_required
def join_team(request):
    if request.method == "POST":
        form = JoinTeamForm(request.POST)

        if form.is_valid():
            team = form.cleaned_data["invite_code"]

            if team.memberships.filter(user=request.user).exists():
                form.add_error(
                    "invite_code",
                    "Kamu sudah menjadi anggota kelompok ini."
                )
            else:
                TeamMembership.objects.create(
                    team=team,
                    user=request.user
                )

                return redirect("participation:dashboard")

    else:
        form = JoinTeamForm()

    return render(
        request,
        "participation/join_team.html",
        {"form": form}
    )

@login_required
def create_task(request, team_id):
    team = get_object_or_404(Team, id=team_id)

    # Pastikan pengguna merupakan anggota kelompok
    if not team.memberships.filter(user=request.user).exists():
        raise PermissionDenied

    if request.method == "POST":
        form = TaskForm(request.POST, team=team)

        if form.is_valid():
            task = form.save(commit=False)
            task.team = team
            task.created_by = request.user
            task.save()

            # Membuat penugasan untuk setiap anggota terpilih
            for membership in form.cleaned_data["assignees"]:
                TaskAssignment.objects.create(
                    task=task,
                    user=membership.user
                )

            return redirect("participation:dashboard")

    else:
        form = TaskForm(team=team)

    return render(
        request,
        "participation/create_task.html",
        {
            "form": form,
            "team": team
        }
    )

@login_required
def task_list(request, team_id):
    team = get_object_or_404(Team, id=team_id)

    # Pastikan pengguna merupakan anggota kelompok
    if not team.memberships.filter(user=request.user).exists():
        raise PermissionDenied

    tasks = Task.objects.filter(team=team).order_by("-created_at")

    return render(
        request,
        "participation/task_list.html",
        {
            "team": team,
            "tasks": tasks
        }
    )