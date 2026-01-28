import os
from django.conf import settings
from django.db import transaction
from django.core.files.base import ContentFile
from django.http import HttpResponse, JsonResponse

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

from .models import EquipmentDataset, EquipmentRecord
from .serializers import DatasetSerializer
from .utils import analyze_industrial_data
from .validators import validate_csv_security

# Add this at the top of backend/api/views.py
def api_root_view(request):
    """Health check for the root URL."""
    return JsonResponse({
        "project": "Industrial Analytics Master Suite",
        "status": "Operational",
        "endpoints": ["/admin/", "/api/upload/", "/api/history/", "/api/demo/", "/api/report/<id>/"]
    })

class IndustrialUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if 'file' not in request.FILES:
            return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)
        return self.process_upload(request.user, request.FILES['file'])

    def process_upload(self, user, file):
        try:
            validate_csv_security(file)
            file.seek(0)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            try:
                df = analyze_industrial_data(file)
            except Exception as e:
                return Response({"error": f"Analytics Error: {str(e)}"}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

            # Rolling History: Keep only last 5
            user_datasets = EquipmentDataset.objects.filter(user=user).order_by('upload_date')
            if user_datasets.count() >= 5:
                user_datasets.first().delete()

            dataset = EquipmentDataset.objects.create(
                user=user,
                name=file.name,
                avg_pressure=df['Pressure'].mean(),
                avg_temp=df['Temperature'].mean(),
                anomaly_count=int(df['is_anomaly'].sum())
            )

            records = [
                EquipmentRecord(
                    dataset=dataset,
                    name=row['Equipment Name'],
                    equipment_type=row.get('Type', 'Industrial'),
                    pressure=row['Pressure'],
                    temperature=row['Temperature'],
                    is_anomaly=row['is_anomaly']
                ) for _, row in df.iterrows()
            ]
            EquipmentRecord.objects.bulk_create(records)
            return Response(DatasetSerializer(dataset).data, status=status.HTTP_201_CREATED)

class DemoUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        sample_csv = "Equipment Name,Type,Flowrate,Pressure,Temperature\nDemo_P1,Pump,120,5.2,110\nDemo_V1,Valve,60,4.1,105\nDemo_R1,Reactor,140,22.5,140"
        file_obj = ContentFile(sample_csv.encode('utf-8'), name='demo_telemetry.csv')
        return IndustrialUploadView().process_upload(request.user, file_obj)

class DatasetHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        datasets = EquipmentDataset.objects.filter(user=request.user).order_by('-upload_date')[:5]
        return Response(DatasetSerializer(datasets, many=True).data)

class DownloadPDFReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, dataset_id):
        try:
            ds = EquipmentDataset.objects.get(id=dataset_id, user=request.user)
            recs = ds.records.all()
            response = HttpResponse(content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="Incident_Report_{ds.id}.pdf"'

            doc = SimpleDocTemplate(response, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()

            elements.append(Paragraph(f"Industrial Audit: {ds.name}", styles['Title']))
            elements.append(Paragraph(f"Status: {'⚠️ ANOMALY DETECTED' if ds.anomaly_count > 0 else '✓ SYSTEM SECURE'}", styles['Normal']))
            elements.append(Spacer(1, 12))

            data = [["Equipment", "Type", "Pressure", "Temp", "Analysis"]]
            for r in recs:
                data.append([r.name, r.equipment_type, f"{r.pressure:.2f}", f"{r.temperature:.1f}", "OUTLIER" if r.is_anomaly else "NORMAL"])

            t = Table(data, colWidths=[140, 90, 80, 80, 90])
            style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e293b")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
            ])

            for i, r in enumerate(recs):
                if r.is_anomaly:
                    style.add('BACKGROUND', (0, i+1), (-1, i+1), colors.yellow)
                    style.add('TEXTCOLOR', (0, i+1), (-1, i+1), colors.red)

            t.setStyle(style)
            elements.append(t)
            doc.build(elements)
            return response
        except Exception:
            return Response(status=404)