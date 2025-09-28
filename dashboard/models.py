from django.db import models

class SensorData(models.Model):
    suhu = models.FloatField()
    kelembapan = models.FloatField()
    status_kipas = models.CharField(max_length=20, blank=True)
    waktu = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.waktu} - {self.suhu}°C / {self.kelembapan}%"

class PredictionLog(models.Model):
    suhu = models.FloatField()
    kelembapan = models.FloatField()
    hasil_ai = models.CharField(max_length=50)
    rekomendasi = models.CharField(max_length=100, blank=True)
    waktu = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.waktu} - {self.hasil_ai}"
