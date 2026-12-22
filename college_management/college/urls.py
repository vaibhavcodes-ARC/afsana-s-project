"""URL routes for the college application."""

from django.urls import path

from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('students/', views.view_students_view, name='view_students'),
    path('students/add/', views.add_student_view, name='add_student'),
    path('students/<int:student_id>/edit/', views.update_student_view, name='update_student'),
    path('students/<int:student_id>/delete/', views.delete_student_view, name='delete_student'),
]
