"""Automated tests for the College Student Management System."""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import College, Student


class CollegeManagementTests(TestCase):
    """Covers registration, authentication, CRUD, validation, and data isolation."""

    def setUp(self):
        # Create two separate colleges with users for isolation and CRUD testing
        self.user_a = User.objects.create_user(
            username='alpha_college',
            email='alpha@example.edu',
            password='StrongPassword@123',
        )
        self.college_a = College.objects.create(
            user=self.user_a,
            college_name='Alpha College',
            college_code='ALPHA01',
            email='alpha@example.edu',
            contact_number='9876543210',
            address='12 Alpha Street, City',
        )

        self.user_b = User.objects.create_user(
            username='beta_college',
            email='beta@example.edu',
            password='StrongPassword@456',
        )
        self.college_b = College.objects.create(
            user=self.user_b,
            college_name='Beta College',
            college_code='BETA02',
            email='beta@example.edu',
            contact_number='9123456789',
            address='34 Beta Road, City',
        )

        self.student_a = Student.objects.create(
            college=self.college_a,
            student_name='Riya Verma',
            roll_number='ROLL001',
            email='riya@alpha.edu',
            mobile_number='9000011111',
            course='BCA',
            semester=3,
        )
        self.student_b = Student.objects.create(
            college=self.college_b,
            student_name='Karan Rao',
            roll_number='ROLL001',  # Same roll number in another college is allowed
            email='karan@beta.edu',
            mobile_number='9000022222',
            course='B.Sc CS',
            semester=2,
        )

    def _register_payload(self, **overrides):
        data = {
            'college_name': 'Gamma Institute',
            'college_code': 'GAMMA03',
            'email': 'gamma@example.edu',
            'contact_number': '9988776655',
            'address': '56 Gamma Avenue, Metro City',
            'username': 'gamma_admin',
            'password': 'GammaPassword@2026',
            'confirm_password': 'GammaPassword@2026',
        }
        data.update(overrides)
        return data

    # --- Registration Tests ---
    def test_successful_college_registration(self):
        response = self.client.post(reverse('register'), self._register_payload())
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(username='gamma_admin').exists())
        college = College.objects.get(college_code='GAMMA03')
        self.assertEqual(college.college_name, 'Gamma Institute')
        # Verify password is stored hashed, never in plain text
        user = User.objects.get(username='gamma_admin')
        self.assertNotEqual(user.password, 'GammaPassword@2026')
        self.assertTrue(user.check_password('GammaPassword@2026'))

    def test_duplicate_username_rejected(self):
        response = self.client.post(
            reverse('register'),
            self._register_payload(username='alpha_college'),
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already taken')
        self.assertFalse(College.objects.filter(college_code='GAMMA03').exists())

    def test_duplicate_college_code_rejected(self):
        response = self.client.post(
            reverse('register'),
            self._register_payload(college_code='alpha01'),
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already registered')
        self.assertFalse(User.objects.filter(username='gamma_admin').exists())

    def test_invalid_registration_form(self):
        response = self.client.post(
            reverse('register'),
            self._register_payload(
                email='not-an-email',
                contact_number='123',
                password='short',
                confirm_password='mismatch',
            ),
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='gamma_admin').exists())
        self.assertContains(response, 'Passwords do not match.')

    # --- Authentication Tests ---
    def test_successful_login(self):
        response = self.client.post(
            reverse('login'),
            {'username': 'alpha_college', 'password': 'StrongPassword@123'},
        )
        self.assertRedirects(response, reverse('dashboard'))

    def test_invalid_login_rejected(self):
        response = self.client.post(
            reverse('login'),
            {'username': 'alpha_college', 'password': 'WrongPassword'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')

    def test_user_without_college_profile_blocked(self):
        User.objects.create_user(
            username='plain_user',
            password='PlainPassword@123',
        )
        response = self.client.post(
            reverse('login'),
            {'username': 'plain_user', 'password': 'PlainPassword@123'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'not linked to any registered college')

    def test_logout_post_only(self):
        self.client.force_login(self.user_a)
        # GET should not log out (405 Method Not Allowed)
        get_response = self.client.get(reverse('logout'))
        self.assertEqual(get_response.status_code, 405)

        post_response = self.client.post(reverse('logout'))
        self.assertRedirects(post_response, reverse('login'))

        # Dashboard should now redirect to login
        dash_response = self.client.get(reverse('dashboard'))
        self.assertRedirects(dash_response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    # --- Dashboard Statistics ---
    def test_dashboard_statistics(self):
        Student.objects.create(
            college=self.college_a,
            student_name='Aman Gill',
            roll_number='ROLL002',
            email='aman@alpha.edu',
            mobile_number='9000033333',
            course='BCA',  # Duplicate course to verify distinct count
            semester=5,
        )
        Student.objects.create(
            college=self.college_a,
            student_name='Neha Sen',
            roll_number='ROLL003',
            email='neha@alpha.edu',
            mobile_number='9000044444',
            course='MCA',
            semester=1,
        )
        self.client.force_login(self.user_a)
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_students'], 3)
        self.assertEqual(response.context['total_courses'], 2)
        self.assertContains(response, 'Alpha College')

    # --- Student CRUD Tests ---
    def test_add_student(self):
        self.client.force_login(self.user_a)
        response = self.client.post(
            reverse('add_student'),
            {
                'student_name': 'Dev Patel',
                'roll_number': 'ROLL010',
                'email': 'dev@alpha.edu',
                'mobile_number': '9876500000',
                'course': 'BBA',
                'semester': 4,
            },
        )
        self.assertRedirects(response, reverse('view_students'))
        student = Student.objects.get(college=self.college_a, roll_number='ROLL010')
        self.assertEqual(student.student_name, 'Dev Patel')

    def test_add_student_invalid_form(self):
        self.client.force_login(self.user_a)
        response = self.client.post(
            reverse('add_student'),
            {
                'student_name': '',
                'roll_number': '',
                'email': 'bad-email',
                'mobile_number': '12',
                'course': 'BCA',
                'semester': 20,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Student.objects.filter(college=self.college_a).count(), 1)

    def test_duplicate_roll_number_same_college_rejected(self):
        self.client.force_login(self.user_a)
        response = self.client.post(
            reverse('add_student'),
            {
                'student_name': 'Duplicate Student',
                'roll_number': 'roll001',
                'email': 'dup@alpha.edu',
                'mobile_number': '9876500099',
                'course': 'BCA',
                'semester': 1,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already exists in your college')

    def test_same_roll_number_allowed_across_colleges(self):
        # Verified in setUp: both college_a and college_b have ROLL001
        self.assertEqual(Student.objects.filter(roll_number='ROLL001').count(), 2)

    def test_view_students_and_search(self):
        self.client.force_login(self.user_a)
        response = self.client.get(reverse('view_students'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Riya Verma')
        # Must NOT see college B's student
        self.assertNotContains(response, 'Karan Rao')

        search_res = self.client.get(reverse('view_students'), {'q': 'Riya'})
        self.assertContains(search_res, 'Riya Verma')

        no_match = self.client.get(reverse('view_students'), {'q': 'NonExistent'})
        self.assertContains(no_match, 'No matching students found')

    def test_update_student(self):
        self.client.force_login(self.user_a)
        response = self.client.post(
            reverse('update_student', args=[self.student_a.id]),
            {
                'student_name': 'Riya Verma Updated',
                'roll_number': 'ROLL001',
                'email': 'riya.new@alpha.edu',
                'mobile_number': '9000011199',
                'course': 'MCA',
                'semester': 4,
            },
        )
        self.assertRedirects(response, reverse('view_students'))
        self.student_a.refresh_from_db()
        self.assertEqual(self.student_a.student_name, 'Riya Verma Updated')
        self.assertEqual(self.student_a.course, 'MCA')
        self.assertEqual(self.student_a.semester, 4)

    def test_delete_student(self):
        self.client.force_login(self.user_a)
        # GET shows confirmation page without deleting
        confirm = self.client.get(reverse('delete_student', args=[self.student_a.id]))
        self.assertEqual(confirm.status_code, 200)
        self.assertContains(confirm, 'Riya Verma')
        self.assertContains(confirm, 'ROLL001')
        self.assertTrue(Student.objects.filter(id=self.student_a.id).exists())

        # POST performs deletion
        delete_res = self.client.post(reverse('delete_student', args=[self.student_a.id]))
        self.assertRedirects(delete_res, reverse('view_students'))
        self.assertFalse(Student.objects.filter(id=self.student_a.id).exists())

    # --- College Isolation Security Tests ---
    def test_unauthorized_access_to_other_college_student(self):
        self.client.force_login(self.user_a)
        edit_get = self.client.get(reverse('update_student', args=[self.student_b.id]))
        delete_get = self.client.get(reverse('delete_student', args=[self.student_b.id]))
        self.assertEqual(edit_get.status_code, 404)
        self.assertEqual(delete_get.status_code, 404)

    def test_unauthorized_modification_of_other_college_student(self):
        self.client.force_login(self.user_a)
        response = self.client.post(
            reverse('update_student', args=[self.student_b.id]),
            {
                'student_name': 'Hacked Name',
                'roll_number': 'ROLL001',
                'email': 'hack@evil.com',
                'mobile_number': '9999999999',
                'course': 'BCA',
                'semester': 1,
            },
        )
        self.assertEqual(response.status_code, 404)
        self.student_b.refresh_from_db()
        self.assertEqual(self.student_b.student_name, 'Karan Rao')

    def test_unauthorized_deletion_of_other_college_student(self):
        self.client.force_login(self.user_a)
        response = self.client.post(reverse('delete_student', args=[self.student_b.id]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Student.objects.filter(id=self.student_b.id).exists())

    # --- Public Pages ---
    def test_public_pages_load(self):
        for name in ('home', 'about', 'register', 'login'):
            res = self.client.get(reverse(name))
            self.assertEqual(res.status_code, 200)
