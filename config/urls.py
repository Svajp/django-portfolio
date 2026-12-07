"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from core.views import (
    home, 
    contact, 
    contact_success, 
    dashboard, 
    message_detail,
    toggle_message_read,
    message_list,
    delete_message,)

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", home, name="home"),
    path("contact/", contact, name="contact"),
    path("contact/success/", contact_success, name="contact_success"),
    path("projects/", include("projects.urls")),
    path("accounts/", include("accounts.urls")),
    path("dashboard/", dashboard, name="dashboard"),
    path("dashboard/messages/", message_list, name="message_list"),
    path("dashboard/message/<int:message_id>/", message_detail, name="message_detail"),
    path("dashboard/message/<int:message_id>/read/", toggle_message_read, name="toggle_message_read"),
    path("dashboard/message/<int:message_id>/delete/", delete_message, name="delete_message"),
]
