from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST, require_http_methods
from django.core.paginator import Paginator
from projects.models import Project
from .forms import ContactForm
from .models import ContactMessage
from django.db.models import Q
from .decorators import staff_permission_required

# Create your views here.
def home(request):
    projects = Project.objects.all().order_by("-created_at")
    
    context = {
        "name": "Richard",
        "technology": "Python & Django",
        "projects": projects,
    }
    
    return render(request, "core/home.html", context)

def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)

        if form.is_valid():
            ContactMessage.objects.create(
                name=form.cleaned_data["name"],
                email=form.cleaned_data["email"],
                message=form.cleaned_data["message"],
            )

            return redirect("contact_success")

    else:
        form = ContactForm()

    return render(request, "core/contact.html", {"form": form})

def contact_success(request):
    return render(request, "core/contact_success.html")

@staff_permission_required("core.view_contactmessage")
def dashboard(request):
    projects_count = Project.objects.count()
    messages_count = ContactMessage.objects.count()
    recent_messages = ContactMessage.objects.order_by("-created_at")[:5]
    unread_count = ContactMessage.objects.filter(is_read=False).count()
    
    context = {
        "projects_count": projects_count,
        "messages_count": messages_count,
        "recent_messages": recent_messages,
        "unread_count": unread_count,
    }

    return render(request, "core/dashboard.html", context)

@staff_permission_required("core.view_contactmessage")
def message_detail(request, message_id):
    message = get_object_or_404(ContactMessage, id=message_id)
    return render(request, "core/message_detail.html", {"message": message})

@staff_permission_required("core.change_contactmessage")
@require_POST
def toggle_message_read(request, message_id):
    message = get_object_or_404(ContactMessage, id=message_id)
    message.is_read = not message.is_read
    message.save(update_fields=["is_read"])
    return redirect("message_detail", message_id=message.id)

@staff_permission_required("core.view_contactmessage")
def message_list(request):
    status = request.GET.get("status", "all")
    query = request.GET.get("q", "").strip()

    messages = ContactMessage.objects.order_by("-created_at", "-id")

    if status == "unread":
        messages = messages.filter(is_read=False)

    elif status == "read":
        messages = messages.filter(is_read=True)

    else:
        status = "all"

    if query:
        messages = messages.filter(
            Q(name__icontains=query) | 
            Q(email__icontains=query) | 
            Q(message__icontains=query)
        )

    paginator = Paginator(messages, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "status": status,
        "query": query,
        "total_messages": paginator.count,
    }

    return render(request, "core/message_list.html", context)

@staff_permission_required("core.delete_contactmessage")
@require_http_methods(["GET", "POST"])
def delete_message(request, message_id):
    message = get_object_or_404(ContactMessage, id=message_id)

    if request.method == "POST":
        message.delete()
        return redirect("message_list")

    return render(request, "core/message_confirm_delete.html", {"message": message})