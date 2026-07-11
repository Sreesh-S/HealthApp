from django.core.management.base import BaseCommand
from reports.models import Report

class Command(BaseCommand):
    help = 'Check the latest report data and prediction'

    def handle(self, *args, **kwargs):
        try:
            report = Report.objects.order_by('-uploaded_at').first()
            if not report:
                self.stdout.write(self.style.WARNING('No reports found.'))
                return

            self.stdout.write(self.style.SUCCESS(f'--- Latest Report (ID: {report.id}) ---'))
            self.stdout.write(f'Uploaded at: {report.uploaded_at}')
            self.stdout.write(f'Prediction: {report.prediction}')

            # Key fields for validation
            key_fields = [
                'hemoglobin', 'rbc', 'wbc', 'platelets', 'blood_sugar', 'cholesterol', 'creatinine'
            ]

            self.stdout.write(self.style.SUCCESS('\n--- Key Fields ---'))
            valid_count = 0
            for field in key_fields:
                value = getattr(report, field)
                if value is not None:
                    valid_count += 1
                    self.stdout.write(f'{field}: {value}')
                else:
                    self.stdout.write(self.style.WARNING(f'{field}: None'))

            self.stdout.write(f'\nValid key fields: {valid_count}/7')

            # All fields
            all_fields = [
                'hemoglobin', 'rbc', 'wbc', 'platelets', 'hematocrit', 'mcv', 'mch', 'mchc', 'rdw',
                'neutrophils', 'lymphocytes', 'monocytes', 'eosinophils', 'basophils',
                'blood_sugar', 'cholesterol', 'creatinine', 'uric_acid', 'urea',
                'bilirubin_total', 'bilirubin_direct', 'bilirubin_indirect',
                'sgpt', 'sgot', 'alp', 'esr', 'crp'
            ]

            self.stdout.write(self.style.SUCCESS('\n--- All Fields ---'))
            for field in all_fields:
                value = getattr(report, field)
                if value is not None:
                    self.stdout.write(f'{field}: {value}')
                else:
                    self.stdout.write(f'{field}: None')

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {e}'))
