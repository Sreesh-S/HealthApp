from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from reports.models import Report
from django.core.files.base import ContentFile
import random
from datetime import timedelta
from django.utils import timezone

class Command(BaseCommand):
    help = 'Create test reports for pagination testing'

    def handle(self, *args, **options):
        # Get or create test users
        users = []
        for i in range(5):
            user, created = User.objects.get_or_create(
                username=f'testuser{i}',
                defaults={
                    'email': f'testuser{i}@example.com',
                    'is_active': True
                }
            )
            if created:
                user.set_password('password123')
                user.save()
            users.append(user)

        # Create 25 test reports
        for i in range(25):
            user = random.choice(users)
            # Create a dummy file content
            file_content = f"Test report content {i}\nPatient: Test Patient {i}\nDate: {timezone.now().date()}\n"

            # Create report
            report = Report.objects.create(
                user=user,
                file=ContentFile(file_content, name=f'test_report_{i}.txt'),
                uploaded_at=timezone.now() - timedelta(days=random.randint(0, 30))
            )

            self.stdout.write(f'Created report {i+1}/25 for user {user.username}')

        self.stdout.write(self.style.SUCCESS('Successfully created 25 test reports'))
