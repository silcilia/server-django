from django.contrib import admin
from django.urls import path, include
from dashboard import views as dash_views


urlpatterns = [
    path("admin/", admin.site.urls),
    path('api/', include("dashboard.urls")),
    path("", include("dashboard.urls"))
]
