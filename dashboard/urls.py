from django.urls import path
from . import views
# from rest_framework_simplejwt.views import (
#     TokenObtainPairView,
#     TokenRefreshView,
#     TokenVerifyView,
# )
# from .views import RegisterView, LogoutView

urlpatterns = [
    # ====== Web Dashboard ======
    path("", views.dashboard_view, name="dashboard"),
    # path("login/", views.login_page, name="login_page"),
    # path("register/", views.register_page, name="register_page"),



    # ====== API Sensor Data ======
    path("api/sensor/", views.sensor_data_create, name="api_sensor_create"),
    path("api/sensor/latest/", views.sensor_latest, name="api_sensor_latest"),
    path("api/sensor/history/", views.sensor_history, name="api_sensor_history"),

    # # ====== AUTHENTIKASI JWT ======
    # path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    # path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # path("api/token/verify/", TokenVerifyView.as_view(), name="token_verify"),

#     # ====== REGISTER & LOGOUT API ======
#     path("api/register/", RegisterView.as_view(), name="register"), 
#     path("api/logout/", LogoutView.as_view(), name="logout"),
]
