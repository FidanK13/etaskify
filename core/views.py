from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from rest_framework import generics, permissions
from .serializers import ( OrganizationSignupSerializer, UserSerializer,UserCreateSerializer, TaskSerializer,)
from .models import User, Task
from django import forms

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "description", "deadline", "status", "assigned_users"]
        widgets = {
            "deadline": forms.DateInput(attrs={"type": "date"}),
            "assigned_users": forms.CheckboxSelectMultiple,
        }
@login_required
def create_task_page(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)

            if hasattr(request.user, "organization") and request.user.organization:
                task.organization = request.user.organization
            else:
                from .models import Organization
                task.organization = Organization.objects.first()

            task.save()
            form.save_m2m()
            return redirect("create_task_page")
    else:
        form = TaskForm()
        form.fields["assigned_users"].queryset = User.objects.all()
    return render(request, "create_task.html", {"form": form})
class SignUpView(generics.CreateAPIView):
    serializer_class = OrganizationSignupSerializer
    permission_classes = [permissions.AllowAny]


class UserCreateView(generics.CreateAPIView):
    serializer_class = UserCreateSerializer

    def get_permissions(self):
        if not self.request.user.is_admin:
            self.permission_denied(self.request, message="Only admins can add users")
        return super().get_permissions()


class TaskCreateListView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.AllowAny]


    def get_queryset(self):
        #org = self.request.user.organization if self.request.user.is_authenticated else None
        user = self.request.user
        if user.is_authenticated:
            return Task.objects.filter(organization=user.organization)
        return Task.objects.none()

class TaskListView(generics.ListAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Task.objects.all()

