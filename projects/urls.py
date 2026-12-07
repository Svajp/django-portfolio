from django.urls import path
from .views import project_detail

urlpatterns = [
    path("<int:project_id>/", project_detail, name="project_detail"),
]