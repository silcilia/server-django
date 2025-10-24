from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from django.apps import apps
import numpy as np

from .models import SensorData, PredictionLog
from .serializers import SensorDataSerializer, PredictionLogSerializer

# ============================================================
# ===================== DASHBOARD VIEW =====================
# ============================================================

def dashboard_view(request):
    """
    Menampilkan dashboard utama (tanpa perlu login).
    """
    return render(request, "dashboard/dashboard.html", {})

# ============================================================
# ====================== SENSOR API =========================
# ============================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def sensor_data_create(request):
    """
    ESP32 POSTs JSON: {"suhu": xx, "kelembapan": yy}
    Bisa diakses tanpa autentikasi.
    """
    suhu = request.data.get("suhu")
    kelembapan = request.data.get("kelembapan")

    if suhu is None or kelembapan is None:
        return Response({"error": "suhu dan kelembapan wajib diisi."},
                        status=status.HTTP_400_BAD_REQUEST)

    status_kipas = "UNKNOWN"

    # Simpan data sensor
    sd = SensorData.objects.create(
        suhu=float(suhu),
        kelembapan=float(kelembapan),
        status_kipas=status_kipas
    )

    # Inference model jika tersedia
    appcfg = apps.get_app_config('dashboard')
    model = getattr(appcfg, "model_obj", None)
    hasil = None
    rekom = ""

    if model is not None:
        try:
            pred = model.predict(np.array([[float(suhu), float(kelembapan)]]))[0]
            hasil = str(pred)

            if str(pred).lower() in ("panas", "bahaya", "high"):
                rekom = "Kipas ON"
                sd.status_kipas = "ON"
            else:
                rekom = "Kipas OFF"
                sd.status_kipas = "OFF"

            sd.save()
            PredictionLog.objects.create(
                suhu=float(suhu),
                kelembapan=float(kelembapan),
                hasil_ai=hasil,
                rekomendasi=rekom
            )
        except Exception as e:
            print("Model inference error:", e)
    else:
        # Default rule jika tidak ada model
        t = float(suhu)
        if t > 30.0:
            sd.status_kipas = "ON"
            rekom = "Kipas ON"
            hasil = "rule_panas"
        else:
            sd.status_kipas = "OFF"
            rekom = "Kipas OFF"
            hasil = "rule_normal"
        sd.save()
        PredictionLog.objects.create(
            suhu=float(suhu),
            kelembapan=float(kelembapan),
            hasil_ai=hasil,
            rekomendasi=rekom
        )

    serializer = SensorDataSerializer(sd)
    return Response({
        "sensor": serializer.data,
        "prediction": {"hasil": hasil, "rekomendasi": rekom}
    }, status=status.HTTP_201_CREATED)

# ============================================================
# ===================== SENSOR LATEST =======================
# ============================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def sensor_latest(request):
    """
    Bisa diakses tanpa autentikasi.
    """
    latest = SensorData.objects.last()
    if not latest:
        return Response({})
    serializer = SensorDataSerializer(latest)
    return Response(serializer.data)

# ============================================================
# ===================== SENSOR HISTORY ======================
# ============================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def sensor_history(request):
    """
    Bisa diakses tanpa autentikasi.
    """
    limit = int(request.GET.get('limit', 200))
    qs = SensorData.objects.order_by('-waktu')[:limit]
    data = SensorDataSerializer(qs, many=True).data
    return Response(list(reversed(data)))