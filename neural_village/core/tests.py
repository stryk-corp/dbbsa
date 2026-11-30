from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AdminDashboardTests(TestCase):
    def test_django_admin_index_uses_dbbsa_dashboard_and_keeps_model_actions(self):
        admin_user = User.objects.create_superuser(
            username='dashboard-admin',
            email='dashboard@example.com',
            password='test-password',
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse('admin:index'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin/index.html')
        self.assertContains(response, 'Welcome back, dashboard-admin')
        self.assertContains(response, 'Applications')
        self.assertContains(response, 'Quiz questions')
        self.assertContains(response, reverse('admin:core_cohort_add'))
        self.assertContains(response, reverse('admin:core_module_add'))
        self.assertContains(response, reverse('super_admin:dashboard'))
        self.assertContains(response, '/static/css/dbbsa-admin.css')
