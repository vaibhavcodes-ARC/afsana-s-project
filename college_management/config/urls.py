"""Root URL configuration for the College Student Management System."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('college.urls')),
]
