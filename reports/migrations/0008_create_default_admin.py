from django.db import migrations

def create_admin_user(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'Admin@123')

class Migration(migrations.Migration):

    dependencies = [
        ('reports', '0007_remove_report_tsh_report_potassium_report_sodium'),
    ]

    operations = [
        migrations.RunPython(create_admin_user),
    ]
