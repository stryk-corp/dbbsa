from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from neural_village.core.models import Cohort, Module, School, Student, User_Profile


class CohortEnrollmentTests(TestCase):
    def setUp(self):
        self.school = School.objects.create(
            name='North School',
            location='Kano',
            primary_contact_email='north@example.com',
            tracks_offered='both',
        )
        self.user = User.objects.create_user(username='learner', password='test-password')
        User_Profile.objects.create(
            user=self.user,
            role='student',
            digital_id='TEST-LEARNER',
            allowed_domains='localhost',
        )
        self.student = Student.objects.create(
            user=self.user,
            school=self.school,
            first_name='Amina',
            last_name='Learner',
            date_of_birth=date(2012, 1, 1),
            track='primary',
        )
        self.module = Module.objects.create(
            code='TEST-101',
            name='Brain Science Basics',
            description='An introductory module.',
            track='primary',
            is_published=True,
        )
        self.cohort = self.create_cohort(self.school, 'North Cohort')
        self.cohort.modules.add(self.module)
        self.client.force_login(self.user)

    def create_cohort(self, school, name, track='primary', max_students=10):
        return Cohort.objects.create(
            school=school,
            name=name,
            track=track,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=30),
            max_students=max_students,
        )

    def test_student_can_enroll_in_eligible_school_cohort_and_see_assigned_modules(self):
        courses_url = reverse('student:courses')
        response = self.client.get(courses_url)

        self.assertContains(response, self.cohort.name)
        self.assertContains(response, self.module.name)

        response = self.client.post(
            reverse('student:enroll_cohort', args=[self.cohort.pk])
        )

        self.assertRedirects(response, courses_url)
        self.student.refresh_from_db()
        self.assertEqual(self.student.cohort, self.cohort)
        self.assertContains(self.client.get(courses_url), self.module.name)

    def test_student_cannot_enroll_in_another_school_or_incompatible_track(self):
        other_school = School.objects.create(
            name='South School',
            location='Abuja',
            primary_contact_email='south@example.com',
            tracks_offered='both',
        )
        other_school_cohort = self.create_cohort(other_school, 'South Cohort')
        secondary_module = Module.objects.create(
            code='TEST-201',
            name='Secondary Module',
            description='A module for the secondary track.',
            track='secondary',
            is_published=True,
        )
        wrong_track_cohort = self.create_cohort(self.school, 'Secondary Cohort', track='secondary')
        wrong_track_cohort.modules.add(secondary_module)

        self.client.post(reverse('student:enroll_cohort', args=[other_school_cohort.pk]))
        self.client.post(reverse('student:enroll_cohort', args=[wrong_track_cohort.pk]))

        self.student.refresh_from_db()
        self.assertIsNone(self.student.cohort_id)
        response = self.client.get(reverse('student:courses'))
        self.assertNotContains(response, other_school_cohort.name)
        self.assertNotContains(response, wrong_track_cohort.name)

    def test_available_cohorts_need_a_published_module_for_student_track(self):
        wrong_track_module = Module.objects.create(
            code='TEST-202',
            name='Published Secondary Module',
            description='Not for this student track.',
            track='secondary',
            is_published=True,
        )
        unpublished_module = Module.objects.create(
            code='TEST-102',
            name='Unpublished Primary Module',
            description='Not ready for students.',
            track='primary',
            is_published=False,
        )
        wrong_module_cohort = self.create_cohort(self.school, 'Wrong module cohort')
        wrong_module_cohort.modules.add(wrong_track_module)
        unpublished_cohort = self.create_cohort(self.school, 'Unpublished module cohort')
        unpublished_cohort.modules.add(unpublished_module)

        response = self.client.get(reverse('student:courses'))

        self.assertNotContains(response, wrong_module_cohort.name)
        self.assertNotContains(response, unpublished_cohort.name)

    def test_student_cannot_exceed_cohort_capacity(self):
        self.cohort.max_students = 1
        self.cohort.save(update_fields=['max_students'])
        other_user = User.objects.create_user(username='second-learner', password='test-password')
        other_student = Student.objects.create(
            user=other_user,
            school=self.school,
            cohort=self.cohort,
            first_name='Second',
            last_name='Learner',
            date_of_birth=date(2012, 2, 2),
            track='primary',
        )

        self.client.post(reverse('student:enroll_cohort', args=[self.cohort.pk]))

        self.student.refresh_from_db()
        self.assertIsNone(self.student.cohort_id)
        self.assertEqual(other_student.cohort_id, self.cohort.pk)
