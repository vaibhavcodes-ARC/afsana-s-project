"""Database models for colleges and their students."""

from django.contrib.auth.models import User
from django.db import models


class College(models.Model):
    """Stores profile details for a registered college linked to a Django User."""

    # One-to-One link ensures each login account belongs to one college profile
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='college',
    )
    college_name = models.CharField(max_length=200)
    college_code = models.CharField(max_length=50, unique=True)
    email = models.EmailField()
    contact_number = models.CharField(max_length=20)
    address = models.TextField()

    class Meta:
        ordering = ['college_name']
        verbose_name = 'College'
        verbose_name_plural = 'Colleges'

    def __str__(self):
        return f'{self.college_name} ({self.college_code})'


class Student(models.Model):
    """Stores a student record belonging to exactly one college."""

    # One-to-Many link: one college can have many students
    college = models.ForeignKey(
        College,
        on_delete=models.CASCADE,
        related_name='students',
    )
    student_name = models.CharField(max_length=150)
    roll_number = models.CharField(max_length=50)
    email = models.EmailField()
    mobile_number = models.CharField(max_length=20)
    course = models.CharField(max_length=100)
    semester = models.PositiveIntegerField()

    class Meta:
        ordering = ['roll_number', 'student_name']
        verbose_name = 'Student'
        verbose_name_plural = 'Students'
        # Roll numbers must be unique within a college, but may repeat across colleges
        constraints = [
            models.UniqueConstraint(
                fields=['college', 'roll_number'],
                name='unique_roll_number_per_college',
            )
        ]

    def __str__(self):
        return f'{self.student_name} - {self.roll_number} ({self.college.college_code})'
