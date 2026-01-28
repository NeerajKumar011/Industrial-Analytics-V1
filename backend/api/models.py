from django.db import models
from django.contrib.auth.models import User

class EquipmentDataset(models.Model):
    """
    Master model representing a single CSV upload session.
    Maintains the aggregate analytics for the "Last 5" rolling history.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    upload_date = models.DateTimeField(auto_now_add=True)
    
    # Pre-calculated analytics for high-speed dashboard rendering
    avg_pressure = models.FloatField(default=0.0)
    avg_temp = models.FloatField(default=0.0)
    anomaly_count = models.IntegerField(default=0)

    class Meta:
        # Ensures the API and Admin always return the newest data first
        ordering = ['-upload_date']

    def __str__(self):
        return f"{self.name} | Avg: {self.avg_pressure:.2f} bar | {self.upload_date.strftime('%Y-%m-%d %H:%M')}"

class EquipmentRecord(models.Model):
    """
    Individual equipment telemetry. Linked to EquipmentDataset via ForeignKey.
    This stores the raw data used for the "Drill-Down" detailed table.
    """
    dataset = models.ForeignKey(
        EquipmentDataset, 
        related_name='records', 
        on_delete=models.CASCADE
    )
    name = models.CharField(max_length=255)
    equipment_type = models.CharField(max_length=100)
    pressure = models.FloatField()
    temperature = models.FloatField()
    is_anomaly = models.BooleanField(default=False)

    def __str__(self):
        status = "⚠️ ANOMALY" if self.is_anomaly else "✓ OK"
        return f"{self.name} ({self.equipment_type}) - {self.pressure} bar - {status}"