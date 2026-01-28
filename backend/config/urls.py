from django.contrib import admin
from django.urls import path, include
from api.views import api_root_view 

urlpatterns = [
    path('', api_root_view, name='api-root'), 
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
]