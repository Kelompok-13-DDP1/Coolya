
from django.urls import path
from . import views

app_name = "participation"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path(
        "buat-kelompok/",
        views.create_team,
        name="create_team"
    ),

    path(
        "kelompok/<int:team_id>/tambah-anggota/",
        views.add_member,
        name="add_member"
    ),

    path(
        "gabung-kelompok/",
        views.join_team,
        name="join_team"
    ),

    path(
        "kelompok/<int:team_id>/buat-tugas/",
        views.create_task,
        name="create_task"
    ),

    path(
        "kelompok/<int:team_id>/tugas/",
        views.task_list,
        name="task_list"
    ),

    path(
        "penugasan/<int:assignment_id>/update-status/",
        views.update_task_status,
        name="update_task_status"
    ),

    path(
        "penugasan/<int:assignment_id>/update-progress/",
        views.update_task_progress,
        name="update_task_progress"
    ),
]
