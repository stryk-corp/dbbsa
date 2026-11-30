from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class SuperAdminDashboardTests(TestCase):
    def test_bootstrap_superuser_can_open_command_centre_without_profile(self):
        user = User.objects.create_superuser(
            username='bootstrap-admin',
            email='admin@example.com',
            password='test-password',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('super_admin:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Admin command centre')
        self.assertContains(response, reverse('admin:core_module_changelist'))
        self.assertContains(response, 'Applications to review')
