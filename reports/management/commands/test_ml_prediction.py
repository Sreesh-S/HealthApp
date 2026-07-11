from django.core.management.base import BaseCommand
from reports.ml_utils import run_ml_prediction
from reports.models import Report, Profile
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = "Test ML prediction function with sample data for different genders"

    def handle(self, *args, **options):
        # Test data with normal values
        test_data = {
            "hemoglobin": 14.5,
            "rbc": 4.8,
            "wbc": 8500,
            "platelets": 250000,
            "hematocrit": 42.0,
            "mcv": 87.5,
            "mch": 30.2,
            "mchc": 34.5,
            "rdw": 12.5,
            "neutrophils": 60.0,
            "lymphocytes": 30.0,
            "monocytes": 6.0,
            "eosinophils": 3.0,
            "basophils": 1.0,
            "blood_sugar": 95.0,
            "cholesterol": 180.0,
            "creatinine": 0.9,
            "urea": 25.0,
            "bilirubin_total": 0.8,
            "bilirubin_direct": 0.2,
            "bilirubin_indirect": 0.6,
            "sgpt": 35.0,
            "esr": 15.0,
            "crp": 3.0,
        }

        # Test with male user
        self.stdout.write("\n=== Testing with Male User ===")
        male_user, created = User.objects.get_or_create(username="test_male")
        male_profile, created = Profile.objects.get_or_create(user=male_user, defaults={"gender": "male"})
        male_profile.gender = "male"
        male_profile.save()

        male_report = Report(**test_data)
        male_report.user = male_user
        male_report.save()

        male_prediction = run_ml_prediction(male_report)
        self.stdout.write(f"Male Prediction: {male_prediction['prediction']}")
        self.stdout.write(f"Male Confidence: {male_prediction['confidence']}%")
        self.stdout.write(f"Male Risk Level: {male_prediction['risk_level']}")
        self.stdout.write(f"Male Field Tips Count: {len([tip for tip in male_prediction['field_tips'].values() if tip])}")
        self.stdout.write(f"Male Group Predictions: {male_prediction['group_predictions']}")

        # Test with female user
        self.stdout.write("\n=== Testing with Female User ===")
        female_user, created = User.objects.get_or_create(username="test_female")
        female_profile, created = Profile.objects.get_or_create(user=female_user, defaults={"gender": "female"})
        female_profile.gender = "female"
        female_profile.save()

        female_report = Report(**test_data)
        female_report.user = female_user
        female_report.save()

        female_prediction = run_ml_prediction(female_report)
        self.stdout.write(f"Female Prediction: {female_prediction['prediction']}")
        self.stdout.write(f"Female Confidence: {female_prediction['confidence']}%")
        self.stdout.write(f"Female Risk Level: {female_prediction['risk_level']}")
        self.stdout.write(f"Female Field Tips Count: {len([tip for tip in female_prediction['field_tips'].values() if tip])}")

        # Test with no gender (general)
        self.stdout.write("\n=== Testing with No Gender (General) ===")
        general_user, created = User.objects.get_or_create(username="test_general")
        general_profile, created = Profile.objects.get_or_create(user=general_user, defaults={"gender": ""})
        general_profile.gender = ""
        general_profile.save()

        general_report = Report(**test_data)
        general_report.user = general_user
        general_report.save()

        general_prediction = run_ml_prediction(general_report)
        self.stdout.write(f"General Prediction: {general_prediction['prediction']}")
        self.stdout.write(f"General Confidence: {general_prediction['confidence']}%")
        self.stdout.write(f"General Risk Level: {general_prediction['risk_level']}")
        self.stdout.write(f"General Field Tips Count: {len([tip for tip in general_prediction['field_tips'].values() if tip])}")

        # Test with missing values
        self.stdout.write("\n=== Testing with Missing Values ===")
        missing_data = test_data.copy()
        missing_data["hemoglobin"] = None
        missing_data["rbc"] = None
        missing_data["blood_sugar"] = None

        missing_report = Report(**missing_data)
        missing_report.user = male_user  # Use male user for defaults
        missing_report.save()

        missing_prediction = run_ml_prediction(missing_report)
        self.stdout.write(f"Missing Values Prediction: {missing_prediction['prediction']}")
        self.stdout.write(f"Missing Values Confidence: {missing_prediction['confidence']}%")
        self.stdout.write(f"Missing Values Risk Level: {missing_prediction['risk_level']}")
        self.stdout.write(f"Missing Values Field Tips Count: {len([tip for tip in missing_prediction['field_tips'].values() if tip])}")

        # Test with abnormal values to check field tips
        self.stdout.write("\n=== Testing with Abnormal Values ===")
        abnormal_data = test_data.copy()
        abnormal_data["hemoglobin"] = 10.0  # Low for male
        abnormal_data["blood_sugar"] = 200.0  # High
        abnormal_data["cholesterol"] = 300.0  # High

        abnormal_report = Report(**abnormal_data)
        abnormal_report.user = male_user
        abnormal_report.save()

        abnormal_prediction = run_ml_prediction(abnormal_report)
        self.stdout.write(f"Abnormal Values Prediction: {abnormal_prediction['prediction']}")
        self.stdout.write(f"Abnormal Values Confidence: {abnormal_prediction['confidence']}%")
        self.stdout.write(f"Abnormal Values Risk Level: {abnormal_prediction['risk_level']}")
        self.stdout.write(f"Abnormal Values Field Tips Count: {len([tip for tip in abnormal_prediction['field_tips'].values() if tip])}")

        # Show some field tips for abnormal case
        abnormal_tips = {k: v for k, v in abnormal_prediction['field_tips'].items() if v}
        self.stdout.write(f"Sample Abnormal Field Tips: {dict(list(abnormal_tips.items())[:3])}")

        self.stdout.write("\n=== Testing Complete ===")
