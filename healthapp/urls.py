from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

# Import views
from reports import views
from reports.views import (
    register_user,
    login_user,
    logout_user,
    upload_report,
    report_result,
    report_history,   # ✅ history page
    admin_dashboard,  # ✅ admin page
    admin_report_detail,  # ✅ admin report detail
    export_reports_csv,  # ✅ admin export
    toggle_user_status,  # ✅ user status toggle
    delete_user,  # ✅ delete user
)

urlpatterns = [
    path("admin/analytics/", views.admin_analytics, name="admin_analytics"),
    path('admin/', admin.site.urls),

    # Auth routes
    path('', login_user, name='home'),  # Home → login
    path('login/', login_user, name='login'),
    path('register/', register_user, name='register'),
    path('logout/', logout_user, name='logout'),

    # App routes
    path('upload-report/', upload_report, name='upload_report'),
    path('report-result/', report_result, name='report_result'),   # keep old flow
    path('report/<int:report_id>/', report_result, name='report_detail'),  # ✅ history detail
    path('report-history/', report_history, name='report_history'),  # ✅ history page

    # Admin module
    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('admin-report/<int:report_id>/', admin_report_detail, name='admin_report_detail'),
    path('export-reports-csv/', export_reports_csv, name='export_reports_csv'),
    path('toggle-user-status/<int:user_id>/', toggle_user_status, name='toggle_user_status'),
    path('delete-user/<int:user_id>/', delete_user, name='delete_user'),

]

# ✅ Serve static & media in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
