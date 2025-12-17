# async_service/urls.py
from django.contrib import admin
from django.urls import path
from calculator.views import calculate_volume

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/calculate/', calculate_volume, name='calculate-volume'),
]