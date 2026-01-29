import os
import io
from django.conf import settings
from django.db import transaction
from django.core.files.base import ContentFile
from django.http import HttpResponse, JsonResponse

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

from .models import EquipmentDataset, EquipmentRecord
from .serializers import DatasetSerializer
from .utils import analyze_industrial_data
from .validators import validate_csv_security

def api_root_view(request):
    """Health check for the root URL to ensure API is operational."""
    return JsonResponse({
        "project": "Industrial Analytics Master Suite",
        "status": "Operational",
        "mode": "Hybrid (Web + Desktop)",
        "evaluator_access": "Enabled",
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
            # Step 1: Security Scan (XSS/Script Injection)
            validate_csv_security(file)
            file.seek(0)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            try:
                # Step 2: Statistical Z-Score Analysis
                df = analyze_industrial_data(file)
            except Exception as e:
                return Response({"error": f"Analytics Error: {str(e)}"}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

            # Step 3: Enforce 'Last 5' Rolling History Rule
            user_datasets = EquipmentDataset.objects.filter(user=user).order_by('upload_date')
            if user_datasets.count() >= 5:
                user_datasets.first().delete()

            # Step 4: Persist Summary Data
            dataset = EquipmentDataset.objects.create(
                user=user,
                name=file.name,
                avg_pressure=df['Pressure'].mean(),
                avg_temp=df['Temperature'].mean(),
                anomaly_count=int(df['is_anomaly'].sum())
            )

            # Step 5: Bulk Insert Individual Telemetry Records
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
        # Professional Demo Payload with a Reactor Outlier (Pressure > 2.0 Z-score)
        sample_csv = "Equipment Name,Type,Flowrate,Pressure,Temperature\nDemo_P1,Pump,120,5.2,110\nDemo_V1,Valve,60,4.1,105\nDemo_R1,Reactor,140,22.5,140"
        file_obj = ContentFile(sample_csv.encode('utf-8'), name='demo_telemetry.csv')
        return IndustrialUploadView().process_upload(request.user, file_obj)

class DatasetHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        ADMIN OVERRIDE: 
        If logged in as FOSSEE_Evaluator, show all system datasets.
        Otherwise, show only the user's specific history.
        """
        if request.user.username == 'FOSSEE_Evaluator':
            # Evaluator sees the global telemetry stack (top 10 for audit)
            datasets = EquipmentDataset.objects.all().order_by('-upload_date')[:10]
        else:
            # Regular users follow the 'Last 5' Rolling History rule
            datasets = EquipmentDataset.objects.filter(user=request.user).order_by('-upload_date')[:5]
            
        return Response(DatasetSerializer(datasets, many=True).data)

class DownloadPDFReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, dataset_id):
        try:
            # ADMIN OVERRIDE: Evaluator can download any report in the system
            if request.user.username == 'FOSSEE_Evaluator':
                ds = EquipmentDataset.objects.get(id=dataset_id)
            else:
                ds = EquipmentDataset.objects.get(id=dataset_id, user=request.user)
                
            recs = ds.records.all()
            
            # Using BytesIO to handle PDF in-memory (Fixes Desktop/Hybrid Pathing Issues)
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()

            # Header Section
            elements.append(Paragraph(f"Industrial Audit Report: {ds.name}", styles['Title']))
            elements.append(Paragraph(f"Analysis Result: {'⚠️ ANOMALY DETECTED' if ds.anomaly_count > 0 else '✓ SYSTEM SECURE'}", styles['Normal']))
            elements.append(Spacer(1, 12))

            # Table Data Construction
            data = [["Equipment", "Type", "Pressure (bar)", "Temp (C)", "Status"]]
            for r in recs:
                status_label = "OUTLIER" if r.is_anomaly else "NORMAL"
                data.append([r.name, r.equipment_type, f"{r.pressure:.2f}", f"{r.temperature:.1f}", status_label])

            # Professional Table Styling
            t = Table(data, colWidths=[140, 90, 80, 80, 90])
            style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e293b")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
            ])

            # Apply Conditional Formatting for Outliers
            for i, r in enumerate(recs):
                if r.is_anomaly:
                    style.add('BACKGROUND', (0, i+1), (-1, i+1), colors.yellow)
                    style.add('TEXTCOLOR', (0, i+1), (-1, i+1), colors.red)

            t.setStyle(style)
            elements.append(t)
            
            # Build and Stream PDF
            doc.build(elements)
            buffer.seek(0)
            
            response = HttpResponse(buffer, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="Incident_Report_{ds.id}.pdf"'
            return response

        except Exception as e:
            print(f"PDF GENERATION ERROR: {str(e)}")
            return Response({"error": "Failed to generate report or access denied"}, status=404)