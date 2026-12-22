"""Management command to populate sample colleges and students safely."""

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction

from college.models import College, Student

SAMPLE_COLLEGES = [
    {
        'username': 'sunrise_admin',
        'password': 'Sunrise@2026',
        'college_name': 'Sunrise Institute of Technology',
        'college_code': 'SIT001',
        'email': 'contact@sunrise-demo.edu',
        'contact_number': '9810011223',
        'address': '14 Academic Park, Sector 7, Bengaluru, Karnataka 560001',
        'students': [
            ('Aarav Sharma', 'CS101', 'aarav.sharma@sunrise-demo.edu', '9876501001', 'BCA', 1),
            ('Priya Nair', 'CS102', 'priya.nair@sunrise-demo.edu', '9876501002', 'BCA', 3),
            ('Rohan Verma', 'CS103', 'rohan.verma@sunrise-demo.edu', '9876501003', 'B.Sc CS', 5),
            ('Ananya Iyer', 'CS104', 'ananya.iyer@sunrise-demo.edu', '9876501004', 'MCA', 2),
            ('Kabir Patel', 'CS105', 'kabir.patel@sunrise-demo.edu', '9876501005', 'BBA', 4),
            ('Sneha Gupta', 'CS106', 'sneha.gupta@sunrise-demo.edu', '9876501006', 'BCA', 5),
            ('Vikram Rao', 'CS107', 'vikram.rao@sunrise-demo.edu', '9876501007', 'B.Sc CS', 1),
            ('Meera Joshi', 'CS108', 'meera.joshi@sunrise-demo.edu', '9876501008', 'MCA', 4),
            ('Arjun Mehta', 'CS109', 'arjun.mehta@sunrise-demo.edu', '9876501009', 'BBA', 2),
            ('Diya Kapoor', 'CS110', 'diya.kapoor@sunrise-demo.edu', '9876501010', 'BCA', 6),
        ],
    },
    {
        'username': 'heritage_admin',
        'password': 'Heritage@2026',
        'college_name': 'Heritage Degree College',
        'college_code': 'HDC002',
        'email': 'office@heritage-demo.edu',
        'contact_number': '9820044556',
        'address': '88 University Road, Civil Lines, Pune, Maharashtra 411004',
        'students': [
            # Notice CS101 intentionally repeats across colleges to demonstrate per-college uniqueness
            ('Ishaan Kulkarni', 'CS101', 'ishaan.k@heritage-demo.edu', '9765402001', 'BCA', 2),
            ('Neha Deshmukh', 'HD202', 'neha.d@heritage-demo.edu', '9765402002', 'B.Com', 4),
            ('Siddharth Menon', 'HD203', 'siddharth.m@heritage-demo.edu', '9765402003', 'B.Sc CS', 3),
            ('Kavya Reddy', 'HD204', 'kavya.r@heritage-demo.edu', '9765402004', 'BCA', 6),
            ('Aditya Singh', 'HD205', 'aditya.s@heritage-demo.edu', '9765402005', 'BBA', 1),
            ('Riya Chatterjee', 'HD206', 'riya.c@heritage-demo.edu', '9765402006', 'B.Com', 6),
            ('Karan Malhotra', 'HD207', 'karan.m@heritage-demo.edu', '9765402007', 'MCA', 1),
            ('Pooja Bhat', 'HD208', 'pooja.b@heritage-demo.edu', '9765402008', 'B.Sc CS', 5),
            ('Nikhil Das', 'HD209', 'nikhil.d@heritage-demo.edu', '9765402009', 'BCA', 4),
            ('Tanvi Saxena', 'HD210', 'tanvi.s@heritage-demo.edu', '9765402010', 'BBA', 3),
        ],
    },
]


class Command(BaseCommand):
    help = 'Seed the database with two fictional colleges and ten students each (idempotent).'

    def handle(self, *args, **options):
        created_colleges = 0
        created_students = 0

        with transaction.atomic():
            for entry in SAMPLE_COLLEGES:
                user, user_created = User.objects.get_or_create(
                    username=entry['username'],
                    defaults={'email': entry['email']},
                )
                if user_created:
                    user.set_password(entry['password'])
                    user.save()

                college, college_created = College.objects.get_or_create(
                    college_code=entry['college_code'],
                    defaults={
                        'user': user,
                        'college_name': entry['college_name'],
                        'email': entry['email'],
                        'contact_number': entry['contact_number'],
                        'address': entry['address'],
                    },
                )
                if college_created:
                    created_colleges += 1

                for name, roll, email, mobile, course, sem in entry['students']:
                    _, student_created = Student.objects.get_or_create(
                        college=college,
                        roll_number=roll,
                        defaults={
                            'student_name': name,
                            'email': email,
                            'mobile_number': mobile,
                            'course': course,
                            'semester': sem,
                        },
                    )
                    if student_created:
                        created_students += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seed complete: {created_colleges} college(s) created, '
                f'{created_students} student(s) created.'
            )
        )
