from django.core.management.base import BaseCommand
from reports.models import Report

class Command(BaseCommand):
    help = 'Inspects the Report data to check for null values in bilirubin_direct field.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('--- Inspecting Report Data ---'))
        reports = Report.objects.all()
        if not reports.exists():
            self.stdout.write(self.style.WARNING('No reports found in the database.'))
            return

        null_count = 0
        non_null_count = 0

        for report in reports:
            if report.bilirubin_direct is None:
                null_count += 1
            else:
                non_null_count += 1
                self.stdout.write(f"Report ID {report.id}: bilirubin_direct = {report.bilirubin_direct}")

        self.stdout.write(self.style.SUCCESS('\n--- Inspection Summary ---'))
        self.stdout.write(f"Total reports inspected: {reports.count()}")
        self.stdout.write(f"Reports with null bilirubin_direct: {null_count}")
        self.stdout.write(f"Reports with non-null bilirubin_direct: {non_null_count}")

        if null_count == reports.count():
            self.stdout.write(self.style.WARNING('\nAll reports have a null value for bilirubin_direct.'))
        elif non_null_count > 0:
            self.stdout.write(self.style.SUCCESS('\nSome reports have non-null values for bilirubin_direct.'))
