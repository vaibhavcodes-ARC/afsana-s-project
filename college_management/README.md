# College Student Management System

A beginner-friendly, multi-college web application built with **Python**, **Django 5.2 LTS**, **SQLite3**, **HTML5**, and **local CSS3**. Each registered college can log in to its own private dashboard and manage its student records with full database persistence and strict data isolation.

## Objectives

- Allow multiple colleges to register and authenticate independently using Django's built-in User system.
- Provide complete Student CRUD (Create, Read, Update, Delete) operations connected to SQLite3 via Django ORM.
- Strictly isolate student records so no college can view, modify, or delete another college's students.
- Deliver a clean, responsive, offline-capable academic interface with zero frontend frameworks or external CDNs.

## Features

- **College Registration & Login** — Transactional User + College creation, password strength validation, hashed passwords, and session-based authentication.
- **Role-Safe Access** — Users without a linked College profile cannot access college pages; all protected routes require login.
- **Dynamic College Dashboard** — Live totals of registered students, distinct courses, college details, and recent additions.
- **Student Management (CRUD)**
  - Add Student (college automatically assigned on server side).
  - View Students in a responsive table with search by name or roll number and empty-state feedback.
  - Update Student with prefilled form and per-college roll number uniqueness checks.
  - Delete Student with a dedicated POST + CSRF confirmation page.
- **Security** — CSRF tokens on all POST forms, POST-only logout and deletion, server-side validation, and college-scoped queries on every student operation.
- **Django Admin Panel** — Superusers can manage all colleges and students with search and filter options.
- **Idempotent Sample Seeding** — `seed_data` populates 2 fictional colleges and 10 students each without duplicating records on repeat runs.

## Technology Stack

- Python 3
- Django 5.2 LTS
- SQLite3
- HTML5 (Django Template Engine with template inheritance)
- Local CSS3 (no Tailwind, Bootstrap, Node.js, or CDNs)
- Django ORM, Forms, ModelForms, and built-in Authentication

## Project Folder Structure

```text
college_management/
├── manage.py
├── db.sqlite3
├── requirements.txt
├── README.md
├── PROJECT_EXPLANATION.md
├── VIVA_GUIDE.md
├── .gitignore
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
└── college/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── views.py
    ├── forms.py
    ├── urls.py
    ├── tests.py
    ├── migrations/
    │   ├── __init__.py
    │   └── 0001_initial.py
    ├── management/
    │   ├── __init__.py
    │   └── commands/
    │       ├── __init__.py
    │       └── seed_data.py
    ├── templates/
    │   ├── base.html
    │   ├── home.html
    │   ├── about.html
    │   ├── register.html
    │   ├── login.html
    │   ├── dashboard.html
    │   ├── add_student.html
    │   ├── view_students.html
    │   ├── update_student.html
    │   └── delete_student.html
    └── static/
        └── css/
            ├── base.css
            ├── home.css
            ├── about.css
            ├── login.css
            ├── register.css
            ├── dashboard.css
            └── student.css
```

## Installation & Setup

Open a terminal inside the `college_management/` directory.

### Virtual Environment Setup (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Virtual Environment Setup (Linux / macOS)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Database Setup & Sample Data

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data
```

### Start the Development Server

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Demonstration Credentials (Local Demo Only)

> **Note:** These fictional credentials are strictly for local academic demonstration and testing.

| College Name | College Code | Username | Password | Students |
| --- | --- | --- | --- | --- |
| Sunrise Institute of Technology | `SIT001` | `sunrise_admin` | `Sunrise@2026` | 10 |
| Heritage Degree College | `HDC002` | `heritage_admin` | `Heritage@2026` | 10 |

Both colleges intentionally include a student with roll number `CS101` to demonstrate that roll numbers are unique **per college**, not globally.

### Optional: Create a Django Admin Superuser

```bash
python manage.py createsuperuser
```

Then visit `http://127.0.0.1:8000/admin/`.

## Application URLs

| URL | Page | Access |
| --- | --- | --- |
| `/` | Home | Public |
| `/about/` | About | Public |
| `/register/` | College Registration | Public |
| `/login/` | College Login | Public |
| `/logout/` | Logout (POST only) | Authenticated |
| `/dashboard/` | College Dashboard | Authenticated College |
| `/students/` | View & Search Students | Authenticated College |
| `/students/add/` | Add Student | Authenticated College |
| `/students/<id>/edit/` | Update Student | Owning College Only |
| `/students/<id>/delete/` | Delete Confirmation & POST Delete | Owning College Only |
| `/admin/` | Django Admin Panel | Superuser Only |

## How to Use the Application

1. Visit `/` and click **Register Your College** (or **College Login** to use demo accounts).
2. After logging in, review your college details, total students, and distinct course count on `/dashboard/`.
3. Click **Add Student** to create a new student record linked automatically to your college.
4. Click **View Students** to view all students, search by name or roll number, or click **Edit** / **Delete**.
5. To delete a student, confirm on the dedicated confirmation page (POST request with CSRF protection).
6. Click **Logout** to securely end your session.

## Running Checks and Automated Tests

```bash
python manage.py check
python manage.py test
```

## Common Errors and Solutions

- **`ModuleNotFoundError: No module named 'django'`** — Activate your virtual environment (`.\venv\Scripts\Activate.ps1` on Windows or `source venv/bin/activate` on Linux) and run `pip install -r requirements.txt`.
- **`OperationalError: no such table`** — Run `python manage.py migrate` inside `college_management/`.
- **PowerShell script execution policy error on Activate.ps1** — Run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once in PowerShell, or invoke `venv\Scripts\python.exe manage.py runserver` directly.
- **`403 Forbidden (CSRF verification failed)`** — Always submit forms through the rendered web pages and avoid reusing stale tabs after logging out.
- **`404 Not Found` on `/students/<id>/edit/`** — Either the student does not exist or it belongs to a different college (data isolation is working as designed).
