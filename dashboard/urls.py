from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),
    path("api/sensor/", views.sensor_data_create, name="api_sensor_create"),
    path("api/sensor/latest/", views.sensor_latest, name="api_sensor_latest"),
    path("api/sensor/history/", views.sensor_history, name="api_sensor_history"),
    path('login/', auth_views.LoginView.as_view(template_name='dashboard/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('register/', views.register_view, name='register'),
]

