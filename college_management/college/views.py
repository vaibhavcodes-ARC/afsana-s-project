"""Function-based views for the College Student Management System."""

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CollegeLoginForm, CollegeRegistrationForm, StudentForm
from .models import College, Student


def get_logged_in_college(user):
    """Return the College profile linked to the logged-in user, or None."""
    return College.objects.filter(user=user).first()


def home_view(request):
    """Render the public home page."""
    return render(request, 'home.html')


def about_view(request):
    """Render the public about page."""
    return render(request, 'about.html')


def register_view(request):
    """Register a new college along with its Django User account."""
    if request.user.is_authenticated and get_logged_in_college(request.user):
        return redirect('dashboard')

    if request.method == 'POST':
        form = CollegeRegistrationForm(request.POST)
        if form.is_valid():
            # Create User and College atomically so partial records are never saved
            with transaction.atomic():
                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    email=form.cleaned_data['email'],
                    password=form.cleaned_data['password'],
                )
                College.objects.create(
                    user=user,
                    college_name=form.cleaned_data['college_name'],
                    college_code=form.cleaned_data['college_code'],
                    email=form.cleaned_data['email'],
                    contact_number=form.cleaned_data['contact_number'],
                    address=form.cleaned_data['address'],
                )

            messages.success(
                request,
                'College registered successfully! Please log in with your credentials.',
            )
            return redirect('login')
        messages.error(request, 'Please correct the errors highlighted below.')
    else:
        form = CollegeRegistrationForm()

    return render(request, 'register.html', {'form': form})


def login_view(request):
    """Authenticate a college user and redirect to the college dashboard."""
    if request.user.is_authenticated and get_logged_in_college(request.user):
        return redirect('dashboard')

    if request.method == 'POST':
        form = CollegeLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username'].strip()
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)

            if user is not None:
                # Prevent non-college accounts (such as admin-only users) from accessing portal
                college = get_logged_in_college(user)
                if college is None:
                    messages.error(
                        request,
                        'This account is not linked to any registered college profile.',
                    )
                    return render(request, 'login.html', {'form': form})

                login(request, user)
                messages.success(request, f'Welcome back, {college.college_name}!')
                return redirect('dashboard')

            messages.error(request, 'Invalid username or password. Please try again.')
        else:
            messages.error(request, 'Please enter both your username and password.')
    else:
        form = CollegeLoginForm()

    return render(request, 'login.html', {'form': form})


@login_required
@require_POST
def logout_view(request):
    """Log out the currently authenticated user using a POST request."""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required
def dashboard_view(request):
    """Display the authenticated college's summary statistics and quick actions."""
    college = get_logged_in_college(request.user)
    if college is None:
        logout(request)
        messages.error(
            request,
            'Access denied. No college profile is associated with this account.',
        )
        return redirect('login')

    # Query only students belonging to the logged-in college
    college_students = Student.objects.filter(college=college)
    total_students = college_students.count()
    total_courses = college_students.values('course').distinct().count()
    recent_students = college_students.order_by('-id')[:5]

    context = {
        'college': college,
        'total_students': total_students,
        'total_courses': total_courses,
        'recent_students': recent_students,
    }
    return render(request, 'dashboard.html', context)


@login_required
def add_student_view(request):
    """Add a new student automatically linked to the authenticated college."""
    college = get_logged_in_college(request.user)
    if college is None:
        logout(request)
        messages.error(
            request,
            'Access denied. No college profile is associated with this account.',
        )
        return redirect('login')

    if request.method == 'POST':
        form = StudentForm(request.POST, college=college)
        if form.is_valid():
            student = form.save(commit=False)
            # Always assign the logged-in college on the server side
            student.college = college
            student.save()
            messages.success(
                request,
                f'Student "{student.student_name}" ({student.roll_number}) added successfully.',
            )
            return redirect('view_students')
        messages.error(request, 'Could not add student. Please fix the errors below.')
    else:
        form = StudentForm(college=college)

    return render(request, 'add_student.html', {'form': form, 'college': college})


@login_required
def view_students_view(request):
    """List and search all students belonging to the authenticated college."""
    college = get_logged_in_college(request.user)
    if college is None:
        logout(request)
        messages.error(
            request,
            'Access denied. No college profile is associated with this account.',
        )
        return redirect('login')

    search_query = request.GET.get('q', '').strip()
    students = Student.objects.filter(college=college)

    if search_query:
        students = students.filter(
            Q(student_name__icontains=search_query)
            | Q(roll_number__icontains=search_query)
        )

    context = {
        'college': college,
        'students': students,
        'search_query': search_query,
        'total_count': students.count(),
    }
    return render(request, 'view_students.html', context)


@login_required
def update_student_view(request, student_id):
    """Edit an existing student belonging strictly to the authenticated college."""
    college = get_logged_in_college(request.user)
    if college is None:
        logout(request)
        messages.error(
            request,
            'Access denied. No college profile is associated with this account.',
        )
        return redirect('login')

    # Always filter by both student_id AND college to enforce data isolation
    student = get_object_or_404(Student, id=student_id, college=college)

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student, college=college)
        if form.is_valid():
            updated_student = form.save(commit=False)
            updated_student.college = college
            updated_student.save()
            messages.success(
                request,
                f'Student "{updated_student.student_name}" updated successfully.',
            )
            return redirect('view_students')
        messages.error(request, 'Could not update student. Please fix the errors below.')
    else:
        form = StudentForm(instance=student, college=college)

    context = {
        'form': form,
        'student': student,
        'college': college,
    }
    return render(request, 'update_student.html', context)


@login_required
def delete_student_view(request, student_id):
    """Show delete confirmation (GET) and delete the student (POST)."""
    college = get_logged_in_college(request.user)
    if college is None:
        logout(request)
        messages.error(
            request,
            'Access denied. No college profile is associated with this account.',
        )
        return redirect('login')

    # Always filter by both student_id AND college to prevent unauthorized deletion
    student = get_object_or_404(Student, id=student_id, college=college)

    if request.method == 'POST':
        student_name = student.student_name
        roll_number = student.roll_number
        student.delete()
        messages.success(
            request,
            f'Student "{student_name}" ({roll_number}) deleted successfully.',
        )
        return redirect('view_students')

    return render(
        request,
        'delete_student.html',
        {'student': student, 'college': college},
    )
