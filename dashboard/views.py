from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.apps import apps
from .models import SensorData, PredictionLog
from .serializers import SensorDataSerializer, PredictionLogSerializer
from django.contrib.auth.decorators import login_required
from django.utils import timezone
import numpy as np
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages
from django.shortcuts import redirect


def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm_password")

        if password != confirm:
            messages.error(request, "Password tidak cocok!")
            return render(request, "dashboard/register.html")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username sudah digunakan!")
            return render(request, "dashboard/register.html")

        # Buat user baru
        user = User.objects.create_user(username=username, password=password)
        user.save()
        login(request, user)
        messages.success(request, "Registrasi berhasil! Anda sudah login.")
        return redirect("dashboard")

    return render(request, "dashboard/register.html")

@login_required
def dashboard_view(request):
    return render(request, "dashboard/dashboard.html", {})

# API: post sensor data
@api_view(['POST'])
def sensor_data_create(request):
    """
    Esper32 POSTs JSON: {"suhu": xx, "kelembapan": yy}
    """
    suhu = request.data.get("suhu")
    kelembapan = request.data.get("kelembapan")
    if suhu is None or kelembapan is None:
        return Response({"error": "suhu and kelembapan required"}, status=status.HTTP_400_BAD_REQUEST)

    # optional: derive status by simple rule or via model
    status_kipas = "UNKNOWN"

    # Save sensor data
    sd = SensorData.objects.create(suhu=float(suhu), kelembapan=float(kelembapan), status_kipas=status_kipas)

    # call model to predict
    appcfg = apps.get_app_config('dashboard')
    model = getattr(appcfg, "model_obj", None)
    hasil = None
    rekom = ""
    if model is not None:
        try:
            # input shape depends on model: here assuming [suhu, kelembapan]
            pred = model.predict(np.array([[float(suhu), float(kelembapan)]]))[0]
            hasil = str(pred)
            # simple mapping to rekomendasi
            if str(pred).lower() in ("panas", "bahaya", "high"):
                rekom = "Kipas ON"
                sd.status_kipas = "ON"
            else:
                rekom = "Kipas OFF"
                sd.status_kipas = "OFF"
            sd.save()
            PredictionLog.objects.create(suhu=float(suhu), kelembapan=float(kelembapan), hasil_ai=hasil, rekomendasi=rekom)
        except Exception as e:
            print("Model inference error:", e)
    else:
        # default simple rule if no model
        t = float(suhu)
        if t > 30.0:
            sd.status_kipas = "ON"
            sd.save()
            rekom = "Kipas ON"
            hasil = "rule_panas"
        else:
            sd.status_kipas = "OFF"
            sd.save()
            rekom = "Kipas OFF"
            hasil = "rule_normal"
        PredictionLog.objects.create(suhu=float(suhu), kelembapan=float(kelembapan), hasil_ai=hasil, rekomendasi=rekom)

    serializer = SensorDataSerializer(sd)
    return Response({"sensor": serializer.data, "prediction": {"hasil": hasil, "rekomendasi": rekom}}, status=status.HTTP_201_CREATED)

# API: latest sensor
@api_view(['GET'])
def sensor_latest(request):
    last = SensorData.objects.order_by('-waktu').first()
    if not last:
        return Response({})
    s = SensorDataSerializer(last)
    return Response(s.data)

# API: history
@api_view(['GET'])
def sensor_history(request):
    # limit optional param
    limit = int(request.GET.get('limit', 200))
    qs = SensorData.objects.order_by('-waktu')[:limit]
    data = SensorDataSerializer(qs, many=True).data
    # return in chronological order
    return Response(list(reversed(data)))
