from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from neural_village.core.models import Cohort, School, User_Profile


class SchoolAdminScopeTests(TestCase):
    def setUp(self):
        self.school = School.objects.create(
            name='Assigned School',
            location='Kano',
            primary_contact_email='assigned@example.com',
            tracks_offered='both',
        )
        self.other_school = School.objects.create(
            name='Other School',
            location='Abuja',
            primary_contact_email='other@example.com',
            tracks_offered='both',
        )
        self.user = User.objects.create_user(
            username='school-manager',
            password='test-password',
        )
        User_Profile.objects.create(
            user=self.user,
            role='school_admin',
            school=self.school,
            digital_id='SCHOOL-MANAGER',
            allowed_domains='localhost',
        )
        self.assigned_cohort = self.create_cohort(self.school, 'Assigned cohort')
        self.other_cohort = self.create_cohort(self.other_school, 'Other school cohort')
        self.client.force_login(self.user)

    def create_cohort(self, school, name):
        return Cohort.objects.create(
            school=school,
            name=name,
            track='primary',
            start_date=date.today(),
            end_date=date.today() + timedelta(days=30),
        )

    def test_school_admin_sees_only_assigned_school_cohorts(self):
        response = self.client.get(reverse('school_admin:cohorts'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.assigned_cohort.name)
        self.assertNotContains(response, self.other_cohort.name)

    def test_school_admin_operational_pages_render(self):
        for page_name in ('hardware', 'onboarding'):
            response = self.client.get(reverse(f'school_admin:{page_name}'))
            self.assertEqual(response.status_code, 200)

    def test_school_admin_cannot_open_global_django_admin(self):
        response = self.client.get('/admin/')

        self.assertRedirects(response, reverse('auth:unauthorized'))

    def test_school_admin_domain_root_opens_school_scoped_dashboard(self):
        response = self.client.get('/', HTTP_HOST='admin.dbbsa.com')

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/portal/school/')
        dashboard = self.client.get('/portal/school/', HTTP_HOST='admin.dbbsa.com')
        self.assertEqual(dashboard.status_code, 200, dashboard.get('Location'))
