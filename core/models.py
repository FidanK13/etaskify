from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import m2m_changed
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings

class Organization(models.Model):
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class User(AbstractUser):

    email = models.EmailField(unique=False)
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, null=True, blank=True, related_name="users"
    )
    is_admin = models.BooleanField(default=False)

    USERNAME_FIELD = "username" #"email"
    REQUIRED_FIELDS = ["email"]

    def __str__(self):
        return self.email


class Task(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("in_progress", "In Progress"),
        ("done", "Done"),
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    deadline = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    assigned_users = models.ManyToManyField(User, related_name="tasks")

    def __str__(self):
        return self.title

@receiver(m2m_changed, sender=Task.assigned_users.through)
def send_task_assignment_email(sender, instance, action, pk_set, **kwargs):
    if action == "post_add":  # triggered when users are assigned
        for user_id in pk_set:
            user = instance.assigned_users.get(id=user_id)
            send_mail(
                subject=f"New Task Assigned: {instance.title}",
                message=f"Hello {user.username},\n\nA new task has been assigned to you:\n\n"
                        f"Title: {instance.title}\nDescription: {instance.description}\n"
                        f"Deadline: {instance.deadline}\nStatus: {instance.status}\n\n"
                        f"- eTaskify",
                from_email= settings.EMAIL_HOST_USER,
                recipient_list=[user.email],
            )