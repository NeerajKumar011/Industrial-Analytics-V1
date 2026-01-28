from django.contrib import admin
from .models import EquipmentDataset, EquipmentRecord

@admin.register(EquipmentDataset)
class EquipmentDatasetAdmin(admin.ModelAdmin):
    list_display = ('name', 'avg_pressure', 'anomaly_count', 'upload_date')

@admin.register(EquipmentRecord)
class EquipmentRecordAdmin(admin.ModelAdmin):
    list_display = ('name', 'pressure', 'is_anomaly', 'dataset')