from django.urls import path
from .views import SignUpView, UserCreateView, TaskCreateListView, create_task_page
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path("signup/", SignUpView.as_view(), name="signup"),
    path("signin/", TokenObtainPairView.as_view(), name="signin"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("users/", UserCreateView.as_view(), name="add_user"),
    path("tasks/", TaskCreateListView.as_view(), name="tasks"),
    path("tasks/create/", create_task_page, name="create_task_page"),

]
