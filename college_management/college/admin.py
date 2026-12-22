"""Django admin configuration for College and Student models."""

from django.contrib import admin

from .models import College, Student


@admin.register(College)
class CollegeAdmin(admin.ModelAdmin):
    list_display = ('college_name', 'college_code', 'email', 'contact_number', 'user')
    search_fields = ('college_name', 'college_code', 'email', 'user__username')
    ordering = ('college_name',)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'roll_number', 'college', 'course', 'semester', 'email', 'mobile_number')
    list_filter = ('college', 'course', 'semester')
    search_fields = ('student_name', 'roll_number', 'email', 'course', 'college__college_code')
    ordering = ('college', 'roll_number')
