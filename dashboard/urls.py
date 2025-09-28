from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),
    path("api/sensor/", views.sensor_data_create, name="api_sensor_create"),
    path("api/sensor/latest/", views.sensor_latest, name="api_sensor_latest"),
    path("api/sensor/history/", views.sensor_history, name="api_sensor_history"),
]

