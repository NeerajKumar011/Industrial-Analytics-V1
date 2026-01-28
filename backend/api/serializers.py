from rest_framework import serializers
from .models import EquipmentDataset, EquipmentRecord

class RecordSerializer(serializers.ModelSerializer):
    """
    Serializes individual equipment telemetry entries.
    Each record represents one row in your uploaded CSV.
    """
    class Meta:
        model = EquipmentRecord
        fields = [
            'id', 
            'name', 
            'equipment_type', 
            'pressure', 
            'temperature', 
            'is_anomaly'
        ]

class DatasetSerializer(serializers.ModelSerializer):
    """
    Serializes the master dataset entry.
    Includes a nested list of all associated equipment records.
    """
    # This line connects the 'EquipmentRecord' related_name to this serializer.
    # Note: Ensure your EquipmentRecord model has related_name='records' in its ForeignKey.
    records = RecordSerializer(many=True, read_only=True)

    class Meta:
        model = EquipmentDataset
        fields = [
            'id', 
            'name', 
            'upload_date', 
            'avg_pressure', 
            'avg_temp', 
            'anomaly_count', 
            'records'
        ]