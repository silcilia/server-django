from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status, serializers
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.apps import apps
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import numpy as np
import requests

from .models import SensorData, PredictionLog
from .serializers import SensorDataSerializer, PredictionLogSerializer

# ============================================================
# ================= REGISTER SERIALIZER ======================
# ============================================================

class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    email = serializers.EmailField(required=False)

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username sudah digunakan.")
        return value

    def validate_password(self, value):
        if len(value) < 6:
            raise serializers.ValidationError("Password minimal 6 karakter.")
        return value

# ============================================================
# ================= REGISTER VIEW (JWT) =====================
# ============================================================

@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = User.objects.create_user(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password'],
            email=serializer.validated_data.get('email', '')
        )

        refresh = RefreshToken.for_user(user)

        return Response({
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email
            },
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }, status=status.HTTP_201_CREATED)

# ============================================================
# ===================== LOGOUT VIEW =========================
# ============================================================

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            token = RefreshToken(refresh_token)
            token.blacklist()  # aktifkan blacklist di settings.py
            return Response({"detail": "Logout berhasil."}, status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response({"detail": "Token tidak valid atau sudah logout."},
                            status=status.HTTP_400_BAD_REQUEST)

# ============================================================
# ===================== LOGIN VIEW ==========================
# ============================================================

def login_view(request):
    """
    Render halaman login.html (frontend login).
    Autentikasi dilakukan via login.js yang memanggil endpoint JWT.
    """
    return render(request, "dashboard/login.html")

# ============================================================
# ===================== DASHBOARD VIEW =====================
# ============================================================

@login_required
def dashboard_view(request):
    """
    Menampilkan dashboard utama (Django Auth login).
    """
    return render(request, "dashboard/dashboard.html", {})

# ============================================================
# ====================== SENSOR API =========================
# ============================================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def sensor_data_create(request):
    """
    ESP32 POSTs JSON: {"suhu": xx, "kelembapan": yy}
    Hanya user dengan token valid bisa POST data.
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
@permission_classes([IsAuthenticated])
def sensor_latest(request):
    """
    Hanya user dengan token valid yang bisa GET data sensor terakhir.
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
@permission_classes([IsAuthenticated])
def sensor_history(request):
    """
    Hanya user dengan token valid yang bisa GET data sensor history.
    """
    limit = int(request.GET.get('limit', 200))
    qs = SensorData.objects.order_by('-waktu')[:limit]
    data = SensorDataSerializer(qs, many=True).data
    return Response(list(reversed(data)))

# ============================================================
# ================ LOGIN & REGISTER PAGE ===================
# ============================================================

def login_page(request):
    """Render halaman login (HTML biasa)"""
    return render(request, "dashboard/login.html")

def register_page(request):
    """Render halaman register dan POST ke API register"""
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Password tidak cocok.")
            return render(request, "dashboard/register.html")

        # Kirim data ke API register
        api_url = request.build_absolute_uri("/api/register/")
        response = requests.post(api_url, json={
            "username": username,
            "password": password
        })

        if response.status_code == 201:
            messages.success(request, "Registrasi berhasil! Silakan login.")
            return redirect("login_page")
        else:
            messages.error(request, f"Gagal registrasi: {response.json().get('detail', 'Periksa data Anda.')}")
            return render(request, "dashboard/register.html")

    return render(request, "dashboard/register.html")
