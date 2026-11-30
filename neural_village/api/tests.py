from datetime import date

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from neural_village.core.models import School, Student, WaitlistEntry


class ApplicationDetailsTests(TestCase):
    def setUp(self):
        self.school = School.objects.create(
            name='Application School',
            location='Kano',
            primary_contact_email='school@example.com',
            tracks_offered='primary',
        )
        self.entry = WaitlistEntry.objects.create(
            email='applicant@example.com',
            status='AWAITING_DETAILS',
        )
        self.url = reverse('apply:apply_details', args=[self.entry.temp_token])

    def test_student_application_requires_school_date_of_birth_and_track(self):
        response = self.client.post(self.url, {
            'full_name': 'Amina Applicant',
            'phone': '+2348000000000',
            'role': 'student',
            'school_id': str(self.school.pk),
            'dob': '2012-01-15',
        })

        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'Choose Primary or Secondary', status_code=400)
        self.entry.refresh_from_db()
        self.assertEqual(self.entry.status, 'AWAITING_DETAILS')

    def test_valid_student_application_saves_track_and_school(self):
        response = self.client.post(self.url, {
            'full_name': 'Amina Applicant',
            'phone': '+2348000000000',
            'role': 'student',
            'school_id': str(self.school.pk),
            'dob': '2012-01-15',
            'track': 'primary',
        })

        self.assertEqual(response.status_code, 200)
        self.entry.refresh_from_db()
        self.assertEqual(self.entry.status, 'PENDING')
        self.assertEqual(self.entry.track, 'primary')
        self.assertEqual(self.entry.target_school, self.school)
        self.assertEqual(self.entry.dob, date(2012, 1, 15))

    def test_student_cannot_choose_track_not_offered_by_school(self):
        response = self.client.post(self.url, {
            'full_name': 'Amina Applicant',
            'phone': '+2348000000000',
            'role': 'student',
            'school_id': str(self.school.pk),
            'dob': '2012-01-15',
            'track': 'secondary',
        })

        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'does not currently offer', status_code=400)

    def test_approving_student_application_creates_student_profile(self):
        self.entry.full_name = 'Amina Applicant'
        self.entry.phone = '+2348000000000'
        self.entry.role_requested = 'student'
        self.entry.target_school = self.school
        self.entry.dob = date(2012, 1, 15)
        self.entry.track = 'primary'
        self.entry.status = 'PENDING'
        self.entry.save()

        self.entry.status = 'APPROVED'
        self.entry.save()

        user = User.objects.get(email=self.entry.email)
        student = Student.objects.get(user=user)
        self.assertEqual(student.school, self.school)
        self.assertEqual(student.track, 'primary')
        self.assertEqual(student.first_name, 'Amina')

    def test_approval_without_student_details_does_not_create_user(self):
        self.entry.role_requested = 'student'
        self.entry.status = 'PENDING'
        self.entry.save()
        self.entry.status = 'APPROVED'

        with self.assertRaisesMessage(ValidationError, 'Student approval requires a full name'):
            self.entry.save()

        self.assertFalse(User.objects.filter(email=self.entry.email).exists())
