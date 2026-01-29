from django.urls import path
from .views import (
    IndustrialUploadView, 
    DatasetHistoryView, 
    DemoUploadView, 
    DownloadPDFReportView
)

urlpatterns = [
    path('upload/', IndustrialUploadView.as_view(), name='api-upload'),
    path('history/', DatasetHistoryView.as_view(), name='api-history'),
    path('demo/', DemoUploadView.as_view(), name='api-demo'),
    path('report/<int:dataset_id>/', DownloadPDFReportView.as_view(), name='api-report'),
]