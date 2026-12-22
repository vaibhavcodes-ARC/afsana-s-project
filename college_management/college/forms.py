"""Django forms for college registration, login, and student management."""

import re

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import College, Student


def validate_phone_number(value, label='Phone number'):
    """Validate that a phone number contains only allowed characters and 10-15 digits."""
    cleaned = value.strip()
    if not re.match(r'^\+?[0-9\-\s]{10,20}$', cleaned):
        raise ValidationError(
            f'Enter a valid {label.lower()} using digits (10 to 15 digits).'
        )
    digits_only = re.sub(r'\D', '', cleaned)
    if len(digits_only) < 10 or len(digits_only) > 15:
        raise ValidationError(
            f'{label} must contain between 10 and 15 digits.'
        )
    return cleaned


class CollegeRegistrationForm(forms.Form):
    """Handles validation for registering a new College and its User account."""

    college_name = forms.CharField(
        max_length=200,
        label='College Name',
        widget=forms.TextInput(attrs={'placeholder': 'e.g., Green Valley Degree College'}),
    )
    college_code = forms.CharField(
        max_length=50,
        label='College Code',
        widget=forms.TextInput(attrs={'placeholder': 'e.g., GVDC01'}),
    )
    email = forms.EmailField(
        label='Email Address',
        widget=forms.EmailInput(attrs={'placeholder': 'info@college.edu'}),
    )
    contact_number = forms.CharField(
        max_length=20,
        label='Contact Number',
        widget=forms.TextInput(attrs={'placeholder': 'e.g., 9876543210'}),
    )
    address = forms.CharField(
        label='College Address',
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Enter full college address'}),
    )
    username = forms.CharField(
        max_length=150,
        label='Username',
        widget=forms.TextInput(attrs={'placeholder': 'Choose a unique login username'}),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'placeholder': 'Minimum 8 characters'}),
    )
    confirm_password = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'placeholder': 'Re-enter your password'}),
    )

    def clean_college_name(self):
        return self.cleaned_data['college_name'].strip()

    def clean_college_code(self):
        code = self.cleaned_data['college_code'].strip().upper()
        if not re.match(r'^[A-Z0-9\-_]+$', code):
            raise ValidationError(
                'College code may contain only letters, numbers, hyphens, and underscores.'
            )
        if College.objects.filter(college_code__iexact=code).exists():
            raise ValidationError('A college with this code is already registered.')
        return code

    def clean_contact_number(self):
        return validate_phone_number(self.cleaned_data['contact_number'], 'Contact number')

    def clean_address(self):
        address = self.cleaned_data['address'].strip()
        if len(address) < 5:
            raise ValidationError('Please enter a complete college address.')
        return address

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if ' ' in username:
            raise ValidationError('Username cannot contain spaces.')
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError('This username is already taken. Please choose another.')
        return username

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password:
            if password != confirm_password:
                self.add_error('confirm_password', 'Passwords do not match.')
            else:
                # Build a temporary unsaved User so similarity validator can check username/email
                temp_user = User(
                    username=cleaned_data.get('username', ''),
                    email=cleaned_data.get('email', ''),
                )
                try:
                    validate_password(password, user=temp_user)
                except ValidationError as error:
                    self.add_error('password', error)

        return cleaned_data


class CollegeLoginForm(forms.Form):
    """Simple login form for college accounts."""

    username = forms.CharField(
        max_length=150,
        label='Username',
        widget=forms.TextInput(attrs={'placeholder': 'Enter your username'}),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter your password'}),
    )


class StudentForm(forms.ModelForm):
    """ModelForm for adding and updating students without exposing the college field."""

    class Meta:
        model = Student
        fields = [
            'student_name',
            'roll_number',
            'email',
            'mobile_number',
            'course',
            'semester',
        ]
        labels = {
            'student_name': 'Student Name',
            'roll_number': 'Roll Number',
            'email': 'Email Address',
            'mobile_number': 'Mobile Number',
            'course': 'Course',
            'semester': 'Semester',
        }
        widgets = {
            'student_name': forms.TextInput(attrs={'placeholder': 'e.g., Aarav Sharma'}),
            'roll_number': forms.TextInput(attrs={'placeholder': 'e.g., BCA2026-001'}),
            'email': forms.EmailInput(attrs={'placeholder': 'student@example.com'}),
            'mobile_number': forms.TextInput(attrs={'placeholder': 'e.g., 9876543210'}),
            'course': forms.TextInput(attrs={'placeholder': 'e.g., BCA, B.Sc CS, BBA'}),
            'semester': forms.NumberInput(attrs={'min': 1, 'max': 12, 'placeholder': '1 - 12'}),
        }

    def __init__(self, *args, college=None, **kwargs):
        self.college = college
        super().__init__(*args, **kwargs)

    def clean_student_name(self):
        return self.cleaned_data['student_name'].strip()

    def clean_roll_number(self):
        roll_number = self.cleaned_data['roll_number'].strip().upper()
        if not roll_number:
            raise ValidationError('Roll number is required.')

        # Check duplicate roll number inside the authenticated college only
        if self.college is not None:
            existing = Student.objects.filter(
                college=self.college,
                roll_number__iexact=roll_number,
            )
            if self.instance and self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            if existing.exists():
                raise ValidationError(
                    'A student with this roll number already exists in your college.'
                )
        return roll_number

    def clean_mobile_number(self):
        return validate_phone_number(self.cleaned_data['mobile_number'], 'Mobile number')

    def clean_course(self):
        return self.cleaned_data['course'].strip()

    def clean_semester(self):
        semester = self.cleaned_data['semester']
        if semester < 1 or semester > 12:
            raise ValidationError('Semester must be between 1 and 12.')
        return semester
