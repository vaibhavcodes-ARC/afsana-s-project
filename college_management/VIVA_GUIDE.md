# Viva Guide — College Student Management System

## 2-Minute Project Introduction (Ready to Speak)

> "Good morning/afternoon. My project is a **College Student Management System** built using **Python, Django 5.2 LTS, SQLite3, HTML5, and local CSS3**.
>
> The goal of the project is to allow multiple colleges to register independently, log in securely, and manage their own student records through a single web portal—without needing any external frontend framework or CDN.
>
> It follows Django's **MVT (Model–View–Template)** architecture with two relational models: `College` linked **One-to-One** with Django's built-in `User` model, and `Student` linked **Many-to-One** with `College` using a `ForeignKey`. A database `UniqueConstraint` guarantees that roll numbers are unique inside each college while still allowing different colleges to reuse the same roll number.
>
> On the security side, the application uses Django password hashing, built-in password validators, session authentication, `@login_required`, CSRF tokens on every POST form, POST-only logout and deletion, and college-scoped ORM queries (`get_object_or_404(Student, id=student_id, college=college)`) so one college can never view, edit, or delete another college's students.
>
> For testing and demonstration, I created an idempotent `seed_data` management command that populates two fictional colleges with ten students each, and a comprehensive automated test suite in `tests.py` covering registration, authentication, CRUD operations, validation, and data isolation. Thank you."

---

## 42 Viva Questions & Easy Answers

### Python Fundamentals

1. **What is Python and why is it used with Django?**
   Python is a high-level, readable programming language. Django is written in Python, making backend logic fast to develop and easy to maintain.

2. **What is a Python dictionary?**
   A key-value data structure (`{key: value}`). In Django views, we pass data to templates using a `context` dictionary.

3. **What is the purpose of `__str__()` in a class?**
   It defines a human-readable string representation of an object—used in Django Admin, shells, and debugging output.

4. **What is a decorator in Python?**
   A function that wraps another function to add behavior. In this project we use `@login_required` and `@require_POST`.

5. **What is a virtual environment (`venv`)?**
   An isolated Python environment that keeps a project's installed packages separate from other projects on the same computer.

### Django Fundamentals & MVT

6. **What is Django?**
   Django is a Python web framework that follows a "batteries-included" philosophy, providing ORM, authentication, forms, templating, security, and an admin panel out of the box.

7. **Explain MVT architecture.**
   **Model** handles database tables and data; **View** handles request/response logic; **Template** renders the HTML shown in the browser.

8. **How is MVT different from MVC?**
   They are very similar: Django's **Template** corresponds to the MVC **View**, and Django's **View** corresponds to the MVC **Controller**. Django itself acts as the dispatcher via URL routing.

9. **What is `manage.py`?**
   A command-line utility generated for each Django project to run the server, create/apply migrations, run tests, and execute custom commands like `seed_data`.

10. **What is the difference between a Django project and a Django app?**
    A **project** (`config`) holds overall configuration and root URLs. An **app** (`college`) is a modular component implementing a specific feature (college and student management).

11. **What is `settings.py` used for?**
    It configures installed apps, middleware, database connection (`db.sqlite3`), template settings, static file paths, password validators, and login redirects.

12. **What is `requirements.txt`?**
    A plain text file listing the Python packages needed to run the project (`Django>=5.2,<5.3`) so others can install them with `pip install -r requirements.txt`.

### Models, SQLite, ORM & Relationships

13. **What is Django ORM?**
    Object-Relational Mapping lets us interact with SQLite tables using Python classes and methods (e.g., `Student.objects.filter(...)`) instead of writing raw SQL.

14. **Why did we use SQLite3?**
    SQLite3 is a lightweight, serverless, file-based relational database built into Python, ideal for local academic projects.

15. **What is a Primary Key?**
    A unique identifier for every row in a table (Django automatically adds an auto-incrementing `id` field as the primary key).

16. **What is a Foreign Key?**
    A field in one table that references the Primary Key of another table. In our project, `Student.college` is a `ForeignKey` pointing to `College.id`.

17. **What is a One-to-One relationship in this project?**
    `College.user` uses `OneToOneField(User)`. Each login account corresponds to exactly one college profile.

18. **What is a One-to-Many relationship in this project?**
    One `College` can have many `Student` records, while each `Student` belongs to exactly one `College`.

19. **What does `on_delete=models.CASCADE` mean?**
    When a parent record is deleted (e.g., a `College`), all child records referencing it (its `Student` records) are automatically deleted to preserve referential integrity.

20. **How did you ensure roll numbers are unique per college, not globally?**
    By adding a `UniqueConstraint(fields=['college', 'roll_number'], name='unique_roll_number_per_college')` in `Student.Meta` and checking uniqueness inside `StudentForm.clean_roll_number()`.

21. **What is the difference between `makemigrations` and `migrate`?**
    `makemigrations` generates Python migration files describing model changes; `migrate` executes those changes on the actual database (`db.sqlite3`).

### Views, URL Routing & CRUD

22. **What are function-based views (FBVs)?**
    Python functions that accept an `HttpRequest` object and return an `HttpResponse` (such as `render()` or `redirect()`). We use FBVs because they are simple and clear for beginners.

23. **How does URL routing work?**
    `config/urls.py` includes `college/urls.py`. When a request hits `/students/5/edit/`, Django matches `students/<int:student_id>/edit/` and calls `update_student_view(request, student_id=5)`.

24. **What does `name='dashboard'` in `path()` do?**
    It lets templates and views refer to the URL by name (`{% url 'dashboard' %}` or `redirect('dashboard')`) instead of hardcoding paths.

25. **What does CRUD stand for and where is each implemented?**
    **C**reate (`add_student_view`), **R**ead (`view_students_view`), **U**pdate (`update_student_view`), and **D**elete (`delete_student_view`).

26. **What is the difference between `GET` and `POST` requests?**
    `GET` retrieves data (like viewing pages or searching with `?q=`). `POST` submits data that changes state on the server (registering, logging in, adding, updating, deleting, logging out).

27. **How does the student search work?**
    `view_students_view` reads `request.GET.get('q')` and filters the logged-in college's students using `Q(student_name__icontains=search_query) | Q(roll_number__icontains=search_query)`.

28. **Why do we use `redirect()` after a successful POST?**
    Following the Post/Redirect/Get (PRG) pattern prevents duplicate form submissions if the user refreshes the browser.

### Templates, Static Files & Forms

29. **What is template inheritance?**
    A child template uses `{% extends 'base.html' %}` to reuse the common layout (navbar, messages, footer) and overrides only specific blocks like `{% block content %}`.

30. **What is the difference between `{% ... %}` and `{{ ... }}` in Django templates?**
    `{% ... %}` runs template tags/logic (loops, `if`, `url`, `csrf_token`). `{{ ... }}` outputs variable values (e.g., `{{ student.student_name }}`).

31. **How are local CSS files loaded in templates?**
    Using `{% load static %}` at the top of the template and `<link rel="stylesheet" href="{% static 'css/base.css' %}">`.

32. **What is a `ModelForm`?**
    A form class (`StudentForm`) generated automatically from a Django model (`Student`), reusing its fields and basic validation while letting us customize widgets and extra rules.

33. **What does `form.save(commit=False)` do?**
    It creates a `Student` Python object from valid form data without writing it to the database yet, allowing the view to securely set `student.college = college` before calling `student.save()`.

34. **Why is the `college` field excluded from `StudentForm`?**
    So a user cannot tamper with the HTML form to assign a student to a different college. The server always assigns the logged-in college.

### Authentication, Sessions & Security

35. **How does Django store passwords?**
    Django never stores plain-text passwords. `User.objects.create_user()` hashes passwords using a strong algorithm (PBKDF2 by default) with a random salt.

36. **What is the difference between `authenticate()` and `login()`?**
    `authenticate()` verifies the username and password and returns a `User` object (or `None`). `login()` attaches that user to the current session cookie.

37. **What are Django sessions?**
    A mechanism that remembers who is logged in across HTTP requests by storing a session ID in a browser cookie and the session data in the server database.

38. **What is CSRF and how do we prevent it?**
    Cross-Site Request Forgery tricks a logged-in user's browser into sending an unwanted POST request. Django prevents it with `CsrfViewMiddleware` and `{% csrf_token %}` inside every POST form.

39. **Why must logout and student deletion use POST requests?**
    So they cannot be triggered accidentally or maliciously by visiting a link, browser prefetching, or an embedded image tag.

40. **Why is `transaction.atomic()` used in college registration?**
    Because we create two rows (`User` and `College`). If creating the `College` fails for any reason, `transaction.atomic()` rolls back the `User` so no orphan account is left in the database.

### Project-Specific & Admin Panel

41. **How do you prevent one college from editing or deleting another college's student by changing the URL ID?**
    Every single-record view fetches the student using `get_object_or_404(Student, id=student_id, college=college)`. If the student belongs to another college, Django returns **404 Not Found**.

42. **What is Django Admin and how is it configured here?**
    It is Django's built-in management interface at `/admin/`. In `college/admin.py`, both `College` and `Student` are registered with `list_display`, `search_fields`, and `list_filter`. Only superusers can access it—regular college accounts cannot.
