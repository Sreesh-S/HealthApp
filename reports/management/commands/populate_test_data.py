from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.core.files import File
from reports.models import Report, Profile
import os
from datetime import datetime, timedelta
import random

class Command(BaseCommand):
    help = 'Populate database with test user and sample reports'

    def handle(self, *args, **kwargs):
        # Create test user
        if not User.objects.filter(username='testuser@example.com').exists():
            user = User.objects.create_user(
                username='testuser@example.com',
                email='testuser@example.com',
                password='testpass123',
                first_name='Test',
                last_name='User'
            )

            Profile.objects.create(
                user=user,
                phone='123-456-7890',
                date_of_birth='1990-01-01',
                gender='male'
            )
            self.stdout.write(self.style.SUCCESS('Created test user: testuser@example.com'))
        else:
            user = User.objects.get(username='testuser@example.com')
            self.stdout.write(self.style.WARNING('Test user already exists'))

        # Create sample reports
        existing_reports = Report.objects.filter(user=user).count()
        if existing_reports == 0:
            # Sample medical data
            sample_data = [
                {
                    'hemoglobin': 14.2,
                    'rbc': 4.8,
                    'wbc': 7500,
                    'platelets': 250000,
                    'cholesterol': 180,
                    'blood_sugar': 95,
                    'prediction': 'Normal',
                    'summary': 'Hb: 14.2, WBC: 7500, Chol: 180, Sugar: 95'
                },
                {
                    'hemoglobin': 11.8,
                    'rbc': 4.2,
                    'wbc': 8200,
                    'platelets': 280000,
                    'cholesterol': 220,
                    'blood_sugar': 140,
                    'prediction': 'High Cholesterol, Diabetes Risk',
                    'summary': 'Hb: 11.8, WBC: 8200, Chol: 220, Sugar: 140'
                },
                {
                    'hemoglobin': 13.5,
                    'rbc': 4.6,
                    'wbc': 6800,
                    'platelets': 320000,
                    'cholesterol': 165,
                    'blood_sugar': 88,
                    'prediction': 'Normal',
                    'summary': 'Hb: 13.5, WBC: 6800, Chol: 165, Sugar: 88'
                }
            ]

            # Create reports without files (to test the template fix)
            for i, data in enumerate(sample_data):
                report = Report.objects.create(
                    user=user,
                    hemoglobin=data['hemoglobin'],
                    rbc=data['rbc'],
                    wbc=data['wbc'],
                    platelets=data['platelets'],
                    cholesterol=data['cholesterol'],
                    blood_sugar=data['blood_sugar'],
                    prediction=data['prediction'],
                    summary=data['summary'],
                    uploaded_at=datetime.now() - timedelta(days=i)
                )
                self.stdout.write(f'Created report {i+1}: {data["summary"]}')

            self.stdout.write(self.style.SUCCESS('Created 3 sample reports'))
        else:
            self.stdout.write(self.style.WARNING(f'Test user already has {existing_reports} reports'))

        self.stdout.write(self.style.SUCCESS('Test data population completed!'))
        self.stdout.write('Login with: testuser@example.com / testpass123')
