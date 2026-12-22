# Project Explanation — College Student Management System

This document explains the entire **College Student Management System** in plain, beginner-friendly English so you can confidently understand and present every part of the project.

---

## 1. What Is Django?

Django is a free, open-source Python web framework that helps developers build secure, database-driven websites quickly. It comes with built-in tools for:

- User authentication and password hashing
- Database access (ORM)
- HTML templating
- Form validation
- CSRF security protection
- Admin dashboard

---

## 2. MVT Architecture

Django uses the **MVT (Model–View–Template)** pattern:

- **Model (`college/models.py`)** — Defines the database tables (`College`, `Student`) and their relationships.
- **View (`college/views.py`)** — Contains Python functions that receive a web request, talk to the database, apply logic, and return a response.
- **Template (`college/templates/*.html`)** — Defines the HTML pages rendered by Django with dynamic data.
- **URLconf (`config/urls.py` and `college/urls.py`)** — Maps each web address (URL) to the right view function.

---

## 3. Application Flowchart

```mermaid
flowchart TD
    A["Visitor Opens Home Page (/)"] --> B{"Already Logged In?"}
    B -- "No" --> C["Register College (/register/)"]
    C --> D["Validate Form & Save User + College in Transaction"]
    D --> E["Login Page (/login/)"]
    B -- "Yes" --> F["College Dashboard (/dashboard/)"]
    E --> G{"Valid Credentials & College Exists?"}
    G -- "No" --> E
    G -- "Yes" --> F
    F --> H["Add Student (/students/add/)"]
    F --> I["View & Search Students (/students/)"]
    I --> J["Update Student (/students/id/edit/)"]
    I --> K["Delete Confirmation (/students/id/delete/)"]
    K -- "POST Confirm" --> I
    F --> L["Logout (POST /logout/)"]
    L --> E
```

---

## 4. Database Structure & ER Diagram

The project uses a single SQLite3 file (`db.sqlite3`) with three main tables working together:

1. Django's built-in **`auth_user`** table stores login credentials securely (hashed passwords).
2. **`college_college`** stores each college's profile and links **One-to-One** to `auth_user`.
3. **`college_student`** stores each student record and links **Many-to-One** to `college_college`.

```mermaid
erDiagram
    AUTH_USER ||--|| COLLEGE : "has one profile (OneToOne)"
    COLLEGE ||--o{ STUDENT : "manages many (ForeignKey)"

    AUTH_USER {
        int id PK
        string username UK
        string password_hash
        string email
    }

    COLLEGE {
        int id PK
        int user_id FK
        string college_name
        string college_code UK
        string email
        string contact_number
        text address
    }

    STUDENT {
        int id PK
        int college_id FK
        string student_name
        string roll_number
        string email
        string mobile_number
        string course
        int semester
    }
```

### Unique Constraint on Roll Number

Inside `Student.Meta`:

```python
constraints = [
    models.UniqueConstraint(
        fields=['college', 'roll_number'],
        name='unique_roll_number_per_college',
    )
]
```

This means **no two students inside the same college** can share a roll number, while **two different colleges** (for example, `SIT001` and `HDC002`) can both have a student with roll number `CS101`.

---

## 5. Explanation of Important Files

| File | Purpose |
| --- | --- |
| `manage.py` | Command-line tool for running server, migrations, seeding, and tests. |
| `config/settings.py` | Project configuration: installed apps, SQLite database, templates, static files, password validators, and login URLs. |
| `config/urls.py` | Top-level URL router sending `/admin/` to Django Admin and everything else to `college/urls.py`. |
| `college/models.py` | Defines `College` and `Student` tables plus relationships and constraints. |
| `college/forms.py` | Defines `CollegeRegistrationForm`, `CollegeLoginForm`, and `StudentForm` with custom validation. |
| `college/views.py` | Contains all function-based views for pages, authentication, dashboard, and CRUD. |
| `college/urls.py` | Maps URLs like `/dashboard/` and `/students/<int:student_id>/edit/` to views. |
| `college/admin.py` | Registers `College` and `Student` with Django Admin (`list_display`, `search_fields`, `list_filter`). |
| `college/management/commands/seed_data.py` | Custom management command to create 2 sample colleges and 20 students safely. |
| `college/tests.py` | Automated test suite verifying auth, validation, CRUD, dashboard stats, and data isolation. |
| `college/templates/` | Server-rendered HTML templates extending `base.html`. |
| `college/static/css/` | Modular local CSS files (`base.css`, `home.css`, `about.css`, `login.css`, `register.css`, `dashboard.css`, `student.css`). |

---

## 6. Explanation of Models (`college/models.py`)

- **`College`** uses `OneToOneField(User, on_delete=models.CASCADE)`. If a User is deleted, their College profile (and students) are deleted too. Its `__str__()` returns `"College Name (CODE)"`.
- **`Student`** uses `ForeignKey(College, on_delete=models.CASCADE, related_name='students')`. One college has many students. Its `__str__()` returns `"Name - Roll (CODE)"`.

---

## 7. Explanation of Forms (`college/forms.py`)

- **`validate_phone_number()`** checks that phone/mobile numbers contain 10 to 15 digits.
- **`CollegeRegistrationForm`** collects both college details and login credentials. It checks:
  - Duplicate username (`User.objects.filter(username__iexact=username).exists()`)
  - Duplicate college code (`College.objects.filter(college_code__iexact=code).exists()`)
  - Matching passwords
  - Password strength via Django's `validate_password()`
- **`CollegeLoginForm`** collects `username` and `password`.
- **`StudentForm`** is a `ModelForm` for `Student`. It deliberately **excludes** `college` so users cannot assign students to another college. In `clean_roll_number()`, it checks uniqueness within `self.college` only (and excludes `self.instance.pk` when updating).

---

## 8. Explanation of Views (`college/views.py`)

1. `get_logged_in_college(user)` — Fetches the `College` linked to the current user, or `None`.
2. `home_view(request)` — Renders the public landing page.
3. `about_view(request)` — Renders project details and architecture overview.
4. `register_view(request)` — Validates `CollegeRegistrationForm`, then uses `with transaction.atomic():` to create both `User` (using `create_user()` so the password is hashed) and `College` together.
5. `login_view(request)` — Calls `authenticate()`, verifies a linked `College` exists (blocking non-college accounts), calls `login()`, and redirects to `dashboard`.
6. `logout_view(request)` — Decorated with `@login_required` and `@require_POST`. Logs out safely and redirects to `login`.
7. `dashboard_view(request)` — Counts total students (`college_students.count()`) and distinct courses (`college_students.values('course').distinct().count()`) plus the 5 most recent students.
8. `add_student_view(request)` — Validates `StudentForm(request.POST, college=college)`, runs `student = form.save(commit=False)`, assigns `student.college = college`, and saves.
9. `view_students_view(request)` — Lists only `Student.objects.filter(college=college)` and applies optional `?q=` search using Django `Q` objects across `student_name` and `roll_number`.
10. `update_student_view(request, student_id)` — Retrieves the student using `get_object_or_404(Student, id=student_id, college=college)`, prefills the form, validates, and saves.
11. `delete_student_view(request, student_id)` — Uses `get_object_or_404(Student, id=student_id, college=college)`. GET displays `delete_student.html`; POST deletes the record and redirects to `view_students`.

---

## 9. How Authentication & College Isolation Work

- Django stores the logged-in user's ID in a server-side session cookie.
- `@login_required` automatically redirects anonymous visitors to `/login/?next=...`.
- Non-college users (for example, a plain Django user or admin account without a `College` profile) are rejected from college pages.
- **Data isolation rule:** Protected single-record views never call `Student.objects.get(id=student_id)` alone. They always call:

```python
student = get_object_or_404(Student, id=student_id, college=college)
```

If College A changes the URL ID to a student belonging to College B, Django returns `404 Not Found` and reveals zero data.

---

## 10. How Data Travels from HTML Form to Database

1. The user opens `/students/add/` (`GET`) and Django renders `add_student.html` with an empty `StudentForm` and a hidden `{% csrf_token %}`.
2. The user fills out the fields and clicks **Save Student** (`POST`).
3. Django's `CsrfViewMiddleware` checks the CSRF token.
4. `add_student_view` passes `request.POST` and the logged-in `college` to `StudentForm`.
5. `form.is_valid()` verifies required fields, email format, mobile digits, semester range, and per-college roll number uniqueness.
6. The view attaches `student.college = college` and calls `student.save()`.
7. Django ORM executes an `INSERT INTO college_student ...` SQL query on `db.sqlite3`.
8. A green success message is queued with `messages.success(...)` and Django redirects to `/students/`.

---

## 11. Templates & Static Files

- Every template starts with `{% extends 'base.html' %}` to reuse the header navigation, flash messages area, and footer.
- Each page loads `base.css` plus its own dedicated stylesheet (e.g., `dashboard.css`, `student.css`) via `{% load static %}` and `{% static 'css/...' %}`.
- No external CDN links or JavaScript frameworks are used, so the project runs completely offline.

---

## 12. Step-by-Step Live Demonstration Procedure

1. Open the terminal inside `college_management/` and run `python manage.py runserver`.
2. Open `http://127.0.0.1:8000/` and show the **Home** and **About** pages.
3. Log in using `sunrise_admin` / `Sunrise@2026` to show the **Sunrise Institute of Technology** dashboard (10 students).
4. Open **View Students** and search for `CS101` (shows **Aarav Sharma**).
5. Add a new student, edit it, and delete it (highlight the POST confirmation page).
6. Note a student ID belonging to Sunrise, log out via **Logout**, and log in as `heritage_admin` / `Heritage@2026`.
7. Search for `CS101` again (shows **Ishaan Kulkarni** — same roll number in another college!).
8. Paste Sunrise's student edit URL (`/students/<id>/edit/`) into the browser address bar to show Django returning **404 Not Found**, proving strict college isolation.
9. Optionally open `/admin/` with a superuser account to show centralized administration.
