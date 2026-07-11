from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    GENDER_CHOICES = [
        ("male", "Male"),
        ("female", "Female"),
        ("other", "Other"),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)

    def __str__(self):
        return self.user.username


class Report(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reports")
    file = models.FileField(upload_to="reports/")  # store uploaded file
    uploaded_at = models.DateTimeField(auto_now_add=True)

    # CBC - Complete Blood Count
    hemoglobin = models.FloatField(null=True, blank=True)
    rbc = models.FloatField(null=True, blank=True)
    wbc = models.FloatField(null=True, blank=True)
    platelets = models.FloatField(null=True, blank=True)
    hematocrit = models.FloatField(null=True, blank=True)
    mcv = models.FloatField(null=True, blank=True)
    mch = models.FloatField(null=True, blank=True)
    mchc = models.FloatField(null=True, blank=True)
    rdw = models.FloatField(null=True, blank=True)
    neutrophils = models.FloatField(null=True, blank=True)
    lymphocytes = models.FloatField(null=True, blank=True)
    monocytes = models.FloatField(null=True, blank=True)
    eosinophils = models.FloatField(null=True, blank=True)
    basophils = models.FloatField(null=True, blank=True)

    # Biochemistry / Metabolic markers
    blood_sugar = models.FloatField(null=True, blank=True)
    sodium = models.FloatField(null=True, blank=True)
    potassium = models.FloatField(null=True, blank=True)
    cholesterol = models.FloatField(null=True, blank=True)
    creatinine = models.FloatField(null=True, blank=True)
    uric_acid = models.FloatField(null=True, blank=True)
    urea = models.FloatField(null=True, blank=True)
    bilirubin_total = models.FloatField(null=True, blank=True)
    bilirubin_direct = models.FloatField(null=True, blank=True)
    bilirubin_indirect = models.FloatField(null=True, blank=True)
    sgpt = models.FloatField(null=True, blank=True)
    sgot = models.FloatField(null=True, blank=True)
    alp = models.FloatField(null=True, blank=True)

    # Inflammatory markers
    esr = models.FloatField(null=True, blank=True)
    crp = models.FloatField(null=True, blank=True)

    # ML prediction
    prediction = models.CharField(max_length=255, null=True, blank=True)

    # Short summary for history page
    summary = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return f"Report {self.id} for {self.user.username}"
