import os
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Ensure a deploy superuser exists using env vars or default credentials.'

    def handle(self, *args, **options):
        User = get_user_model()
        username = os.environ.get('DEPLOY_SUPERUSER_USERNAME')
        password = os.environ.get('DEPLOY_SUPERUSER_PASSWORD')
        email = os.environ.get('DEPLOY_SUPERUSER_EMAIL', 'admin@dbbsa.com')

        if not username and not password:
            self.stdout.write(self.style.WARNING(
                'DEPLOY_SUPERUSER_USERNAME/PASSWORD not set; skipping superuser creation.'
            ))
            return
        if not username or not password:
            raise CommandError(
                'Both DEPLOY_SUPERUSER_USERNAME and DEPLOY_SUPERUSER_PASSWORD are required.'
            )

        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.SUCCESS(f'Superuser "{username}" already exists.'))
            return

        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS(f'Created superuser "{username}".'))
