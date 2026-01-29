from django.contrib import admin
from .models import EquipmentDataset, EquipmentRecord

@admin.register(EquipmentDataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'user', 'anomaly_count', 'upload_date')
    list_filter = ('user', 'upload_date')

@admin.register(EquipmentRecord)
class RecordAdmin(admin.ModelAdmin):
    list_display = ('name', 'dataset', 'pressure', 'temperature', 'is_anomaly')
    list_filter = ('is_anomaly', 'equipment_type')