from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Prefetch
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import (
    Team,
    TeamMembership,
    Task,
    TaskAssignment,
    ProgressHistory,
    ActivityLog,
    Evidence,
)

from .forms import (
    TeamForm,
    AddMemberForm,
    JoinTeamForm,
    TaskForm,
    ProgressUpdateForm,
)


@login_required
def dashboard(request):
    teams = Team.objects.filter(
        memberships__user=request.user
    ).distinct()

    tasks = Task.objects.filter(team__in=teams).prefetch_related("assignments")
    assignments = TaskAssignment.objects.filter(task__team__in=teams)
    total_assignments = assignments.count()
    completed_assignments = assignments.filter(status="completed").count()
    progress_total = sum(
        100 if assignment.status == "completed" else assignment.progress
        for assignment in assignments
    )
    progress = round(progress_total / total_assignments) if total_assignments else 0

    recent_activities = ActivityLog.objects.filter(
        assignment__task__team__in=teams
    ).select_related(
        "assignment__user",
        "assignment__task",
    ).order_by("-created_at")[:5]
    recent_evidence = Evidence.objects.filter(
        activity__assignment__task__team__in=teams
    ).select_related(
        "activity__assignment__user",
        "activity__assignment__task",
    ).order_by("-uploaded_at")[:5]

    return render(
        request,
        "participation/dashboard.html",
        {
            "teams": teams,
            "dashboard_stats": {
                "teams": teams.count(),
                "tasks": tasks.count(),
                "members": TeamMembership.objects.filter(team__in=teams).count(),
                "completed": completed_assignments,
                "progress": progress,
            },
            "recent_activities": recent_activities,
            "recent_evidence": recent_evidence,
        }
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

            return redirect(
                "participation:task_list",
                team_id=team.id
            )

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

    history_queryset = ProgressHistory.objects.order_by("created_at")
    evidence_queryset = Evidence.objects.order_by("-uploaded_at")
    activity_queryset = ActivityLog.objects.prefetch_related(
        Prefetch("evidences", queryset=evidence_queryset)
    ).order_by("-created_at")
    assignment_queryset = TaskAssignment.objects.select_related(
        "user"
    ).prefetch_related(
        Prefetch("progress_history", queryset=history_queryset),
        Prefetch("activities", queryset=activity_queryset),
    )
    tasks = list(
        Task.objects.filter(team=team)
        .order_by("-created_at")
        .prefetch_related(
            Prefetch("assignments", queryset=assignment_queryset)
        )
    )

    now = timezone.now()
    total_assignments = 0
    total_progress = 0
    completed_task_count = 0
    overdue_task_count = 0

    for task in tasks:
        assignments = list(task.assignments.all())
        task.rows = assignments
        task.assignment_count = len(assignments)
        task.completed_assignment_count = sum(
            assignment.status == "completed"
            for assignment in assignments
        )
        task.average_progress = 0

        for assignment in assignments:
            assignment.display_progress = (
                100
                if assignment.status == "completed"
                else min(100, max(0, assignment.progress))
            )
            total_progress += assignment.display_progress
            assignment.progress = assignment.display_progress
            assignment.is_mine = assignment.user_id == request.user.id
            assignment.history = list(assignment.progress_history.all())
            assignment.activity_items = list(assignment.activities.all())[:5]
            previous_progress = 0
            for history in assignment.history:
                history.previous_progress = previous_progress
                previous_progress = history.progress

        if assignments:
            task.average_progress = round(
                sum(
                    assignment.display_progress
                    for assignment in assignments
                ) / len(assignments)
            )

        if assignments and all(
            assignment.status == "completed"
            or assignment.display_progress == 100
            for assignment in assignments
        ):
            task.progress_status = "completed"
            task.progress_status_label = "Selesai"
            completed_task_count += 1
        elif any(
            assignment.status == "in_progress"
            or assignment.display_progress > 0
            for assignment in assignments
        ):
            task.progress_status = "in_progress"
            task.progress_status_label = "Sedang berjalan"
        else:
            task.progress_status = "not_started"
            task.progress_status_label = "Belum dimulai"

        task.is_overdue = bool(
            task.deadline
            and task.deadline < now
            and task.progress_status != "completed"
        )
        overdue_task_count += task.is_overdue
        total_assignments += len(assignments)
        task.status = task.progress_status
        task.status_display = task.progress_status_label
        task.progress = task.average_progress

    team_progress = (
        round(total_progress / total_assignments)
        if total_assignments
        else 0
    )

    return render(
        request,
        "participation/task_list.html",
        {
            "team": team,
            "tasks": tasks,
            "summary": {
                "total": len(tasks),
                "members": team.memberships.count(),
                "completed": completed_task_count,
                "need_news": overdue_task_count,
            },
        }
    )


@login_required
@require_POST
def update_task_status(request, assignment_id):
    assignment = get_object_or_404(
        TaskAssignment,
        id=assignment_id,
        user=request.user
    )

    if request.method == "POST":
        new_status = request.POST.get("status")

        allowed_statuses = dict(
            TaskAssignment._meta.get_field("status").choices
        )

        if new_status in allowed_statuses:
            previous_status = assignment.status
            assignment.status = new_status
            update_fields = ["status"]
            if new_status == "completed":
                assignment.progress = 100
                update_fields.append("progress")
            elif new_status == "not_started":
                assignment.progress = 0
                update_fields.append("progress")
            assignment.save(update_fields=update_fields)
            if previous_status != new_status:
                ActivityLog.objects.create(
                    assignment=assignment,
                    description=(
                        f"Status tugas diperbarui menjadi "
                        f"{allowed_statuses[new_status]}."
                    ),
                )

    return redirect(
        "participation:task_list",
        team_id=assignment.task.team_id
    )


@login_required
@require_POST
def update_task_progress(request, assignment_id):
    assignment = get_object_or_404(
        TaskAssignment,
        id=assignment_id,
        user=request.user
    )

    form = ProgressUpdateForm(request.POST, request.FILES)
    if form.is_valid():
        new_progress = form.cleaned_data["progress"]
        note = form.cleaned_data["note"].strip()
        evidence_file = form.cleaned_data.get("evidence_file")
        evidence_description = form.cleaned_data[
            "evidence_description"
        ].strip()

        assignment.progress = new_progress
        if new_progress == 100:
            assignment.status = "completed"
        elif new_progress > 0:
            assignment.status = "in_progress"
        else:
            assignment.status = "not_started"
        assignment.save(update_fields=["progress", "status"])

        ProgressHistory.objects.create(
            assignment=assignment,
            progress=new_progress,
            note=note
        )

        activity_description = f"Progres diperbarui menjadi {new_progress}%."
        if note:
            activity_description += f" {note}"
        activity = ActivityLog.objects.create(
            assignment=assignment,
            description=activity_description,
        )

        if evidence_file:
            Evidence.objects.create(
                activity=activity,
                file=evidence_file,
                description=evidence_description,
            )

    return redirect(
        "participation:task_list",
        team_id=assignment.task.team_id
    )
