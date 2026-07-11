from django.contrib import admin
from .models import Profile, Report

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'gender', 'date_of_birth']
    list_filter = ['gender']
    search_fields = ['user__username', 'user__email', 'phone']

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'uploaded_at', 'prediction', 'summary']
    list_filter = ['uploaded_at', 'prediction']
    search_fields = ['user__username', 'summary']
    readonly_fields = ['uploaded_at']
    fieldsets = (
        ('User & File', {
            'fields': ('user', 'file', 'uploaded_at')
        }),
        ('CBC Parameters', {
            'fields': ('hemoglobin', 'rbc', 'wbc', 'platelets', 'hematocrit', 'mcv', 'mch', 'mchc', 'rdw', 'neutrophils', 'lymphocytes', 'monocytes', 'eosinophils', 'basophils'),
            'classes': ('collapse',)
        }),
        ('Biochemistry', {
            'fields': ('blood_sugar', 'cholesterol', 'creatinine', 'uric_acid', 'urea', 'bilirubin_total', 'bilirubin_direct', 'bilirubin_indirect', 'sgpt', 'sgot', 'alp'),
            'classes': ('collapse',)
        }),
        ('Inflammatory', {
            'fields': ('esr', 'crp')
        }),
        ('Analysis', {
            'fields': ('prediction', 'summary'),
            'classes': ('collapse',)
        }),
    )
