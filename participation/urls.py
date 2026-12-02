
from django.urls import path
from . import views

app_name = "participation"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("buat-kelompok/", views.create_team, name="create_team"),
]
