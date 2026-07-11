from datetime import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.password_validation import validate_password
from django.http import HttpResponse, JsonResponse
from .models import Report
from .ml_utils import run_ml_prediction
import json 
import logging
import re

from PIL import Image
import pytesseract
import fitz  # PyMuPDF
import io

from .models import Profile, Report
from .forms import ReportForm

# Clinical reference ranges
REFERENCE_RANGES = {
    "Hemoglobin": {"male": (13.5, 17.5), "female": (12, 15.5)},
    "RBC": {"male": (4.7, 6.1), "female": (4.2, 5.4)},
    "WBC Count": (4000, 11000),
    "Platelet Count": (150000, 450000),
    "Hematocrit": {"male": (38, 50), "female": (36, 44)},
    "MCV": (80, 100),
    "MCH": (27, 33),
    "MCHC": (32, 36),
    "RDW": (11.5, 14.5),
    "Neutrophils": (40, 80),
    "Lymphocytes": (20, 40),
    "Monocytes": (2, 8),
    "Eosinophils": (1, 6),
    "Basophils": (0, 1),
    "Blood Sugar": (70, 160),
    "Sodium": (135, 148),
    "Potassium": (3.5, 5.3),
    "Cholesterol": (0, 200),
    "Creatinine": (0.6, 1.3),
    "Uric Acid": (3.5, 7.2),
    "Urea": (18, 55),
    "Bilirubin Total": (0.1, 1.2),
    "Bilirubin Direct": (0, 0.3),
    "Bilirubin Indirect": (0.1, 0.9),
    "SGPT (ALT)": (7, 56),
    "SGOT (AST)": (10, 40),
    "ALP": (44, 147),
    "ESR": (0, 20),
    "CRP": (0, 10)
}

# Parameter-specific tips for low and high values
FIELD_TIPS = {
    "Hemoglobin": {
        "low": "Low Hemoglobin may indicate anemia. Increase iron-rich foods (spinach, liver, beans). Consider iron supplements if recommended by a doctor.",
        "high": "High Hemoglobin may indicate dehydration or polycythemia. Stay hydrated and consult your doctor for further evaluation."
    },
    "RBC": {
        "low": "Low RBC may indicate anemia. Eat iron and vitamin B12-rich foods. Consult a doctor if symptoms persist.",
        "high": "High RBC may indicate dehydration or lung disease. Stay hydrated and consult your doctor."
    },
    "WBC Count": {
        "low": "Low WBC may indicate infection or immune deficiency. Maintain hygiene and consult your doctor.",
        "high": "High WBC may indicate infection or inflammation. Stay hydrated and consult your doctor for further evaluation."
    },
    "Platelet Count": {
        "low": "Low Platelet Count may indicate bleeding disorders. Avoid injury and consult your doctor.",
        "high": "High Platelet Count may indicate clotting issues. Consult your doctor for evaluation."
    },
    "Hematocrit": {
        "low": "Low Hematocrit may indicate anemia. Increase iron intake and consult your doctor.",
        "high": "High Hematocrit may indicate dehydration. Increase fluid intake and consult your doctor."
    },
    "MCV": {
        "low": "Low MCV may indicate microcytic anemia. Consult your doctor for vitamin deficiencies.",
        "high": "High MCV may indicate macrocytic anemia. Check vitamin B12 and folate levels with your doctor."
    },
    "MCH": {
        "low": "Low MCH may indicate hypochromic anemia. Consult your doctor for iron or vitamin deficiencies.",
        "high": "High MCH may indicate hyperchromic anemia. Consult your doctor for evaluation."
    },
    "MCHC": {
        "low": "Low MCHC may indicate anemia. Increase iron-rich foods and consult your doctor.",
        "high": "High MCHC may indicate spherocytosis. Consult your doctor for further tests."
    },
    "RDW": {
        "low": "Low RDW is usually not concerning but monitor with other CBC values.",
        "high": "High RDW may indicate anemia or nutritional deficiencies. Consult your doctor."
    },
    "Neutrophils": {
        "low": "Low Neutrophils may indicate neutropenia. Consult your doctor for infection risk.",
        "high": "High Neutrophils may indicate bacterial infection. Consult your doctor."
    },
    "Lymphocytes": {
        "low": "Low Lymphocytes may indicate immune deficiency. Consult your doctor.",
        "high": "High Lymphocytes may indicate viral infection. Consult your doctor."
    },
    "Monocytes": {
        "low": "Low Monocytes may indicate bone marrow issues. Consult your doctor.",
        "high": "High Monocytes may indicate chronic infection. Consult your doctor."
    },
    "Eosinophils": {
        "low": "Low Eosinophils may indicate stress or corticosteroid use. Consult your doctor if needed.",
        "high": "High Eosinophils may indicate allergies or parasitic infection. Consult your doctor."
    },
    "Basophils": {
        "low": "Low Basophils are usually not concerning.",
        "high": "High Basophils may indicate inflammation or leukemia. Consult your doctor."
    },
    "Blood Sugar": {
        "low": "Low Blood Sugar may indicate hypoglycemia. Eat balanced meals and consult your doctor.",
        "high": "High Blood Sugar may indicate diabetes. Reduce sugar intake, exercise regularly, and monitor levels. See a doctor if consistently high."
    },
    "Cholesterol": {
        "low": "Low Cholesterol is generally not harmful but consult your doctor.",
        "high": "High Cholesterol may indicate heart risk. Reduce saturated fats, exercise, and consult your doctor."
    },
    "Creatinine": {
        "low": "Low Creatinine may indicate low muscle mass. Consult your doctor.",
        "high": "High Creatinine may indicate kidney issues. Stay hydrated and consult your doctor."
    },
    "Uric Acid": {
        "low": "Low Uric Acid is usually not concerning.",
        "high": "High Uric Acid may indicate gout. Reduce purine-rich foods (red meat, organ meats) and consult your doctor."
    },
    "Urea": {
        "low": "Low Urea may indicate liver issues or low protein intake. Consult your doctor.",
        "high": "High Urea may indicate kidney issues. Stay hydrated and consult your doctor."
    },
    "Bilirubin Total": {
        "low": "Low Bilirubin is usually not concerning.",
        "high": "High Bilirubin may indicate liver issues. Avoid alcohol and consult your doctor."
    },
    "Bilirubin Direct": {
        "low": "Low Bilirubin Direct is usually not concerning.",
        "high": "High Bilirubin Direct may indicate liver or bile duct issues. Consult your doctor."
    },
    "Bilirubin Indirect": {
        "low": "Low Bilirubin Indirect is usually not concerning.",
        "high": "High Bilirubin Indirect may indicate hemolytic anemia. Consult your doctor."
    },
    "SGPT (ALT)": {
        "low": "Low SGPT is usually not concerning.",
        "high": "High SGPT may indicate liver damage. Avoid alcohol and consult your doctor."
    },
    "SGOT (AST)": {
        "low": "Low SGOT is usually not concerning.",
        "high": "High SGOT may indicate liver or heart issues. Consult your doctor."
    },
    "ALP": {
        "low": "Low ALP may indicate malnutrition. Consult your doctor.",
        "high": "High ALP may indicate liver or bone issues. Consult your doctor."
    },
    "ESR": {
        "low": "Low ESR is usually not concerning.",
        "high": "High ESR may indicate inflammation. Consult your doctor."
    },
    "CRP": {
        "low": "Low CRP is usually not concerning.",
        "high": "High CRP may indicate inflammation or infection. Consult your doctor."
    }
}

def get_status_and_recommendation(param, value, gender=None):
    """Return Low/Normal/High status and recommendation"""
    # Handle gender-specific ranges
    if isinstance(REFERENCE_RANGES[param], dict):
        low, high = REFERENCE_RANGES[param][gender]
    else:
        low, high = REFERENCE_RANGES[param]

    try:
        val = float(value)
    except (ValueError, TypeError):
        return "Unknown", ""  # Missing/invalid values

    if val < low:
        status = "Low"
        recommendation = FIELD_TIPS.get(param, "Please consult your doctor.")
    elif val > high:
        status = "High"
        recommendation = FIELD_TIPS.get(param, "Please consult your doctor.")
    else:
        status = "Normal"
        recommendation = ""  # No recommendation for normal

    return status, recommendation

# set up logger
logger = logging.getLogger(__name__)

# ========= AUTH VIEWS =========
def register_user(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip().lower()
        phone = request.POST.get("phone", "").strip()
        date_of_birth_str = request.POST.get("date_of_birth")
        gender = request.POST.get("gender", "")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        terms = request.POST.get("terms")

        if not terms:
            return render(request, "register.html", {"error": "You must accept the Terms to continue."})

        if password != confirm_password:
            return render(request, "register.html", {"error": "Passwords do not match."})

        if not email:
            return render(request, "register.html", {"error": "Email is required."})

        if User.objects.filter(email=email).exists() or User.objects.filter(username=email).exists():
            return render(request, "register.html", {"error": "Email already registered."})

        try:
            validate_password(password)
        except Exception as e:
            return render(request, "register.html", {"error": str(e)})

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )

        date_of_birth = None
        if date_of_birth_str:
            try:
                date_of_birth = datetime.strptime(date_of_birth_str, "%Y-%m-%d").date()
            except ValueError:
                return render(request, "register.html", {"error": "Invalid date format for Date of Birth. Use YYYY-MM-DD."})

        Profile.objects.create(
            user=user,
            phone=phone,
            date_of_birth=date_of_birth,
            gender=gender,
        )

        login(request, user)
        messages.success(request, "Account created! Please upload your report.")
        return redirect("upload_report")

    return render(request, "register.html")


def login_user(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_staff:
                return redirect("admin_dashboard")
            else:
                return redirect("upload_report")
        else:
            return render(request, "login.html", {"error": "Invalid username or password"})
    return render(request, "login.html")


def logout_user(request):
    logout(request)
    return redirect("login")


# ========= REPORT VIEWS =========
@login_required
def report_result(request, report_id=None):
    """
    If report_id provided -> show that saved report (history/detail)
    Else -> show the last report for the current user (if any)
    """
    report = None
    if report_id:
        try:
            # Allow admins to view any report
            if request.user.is_staff:
                report = Report.objects.get(id=report_id)
            else:
                report = Report.objects.get(id=report_id, user=request.user)
        except Report.DoesNotExist:
            messages.error(request, "Report not found.")
            return redirect("report_history")
    else:
        # fallback to most recent report for this user
        report = Report.objects.filter(user=request.user).order_by("-uploaded_at").first()
        if not report:
            messages.info(request, "No reports found. Please upload one.")
            return redirect("upload_report")

    # Define key parameters for validation
    key_fields = ["Hemoglobin", "RBC", "WBC Count", "Platelet Count", "Blood Sugar", "Cholesterol", "Creatinine"]
    field_model_map = {
        "Hemoglobin": "hemoglobin",
        "RBC": "rbc",
        "WBC Count": "wbc",
        "Platelet Count": "platelets",
        "Blood Sugar": "blood_sugar",
                "Sodium": "sodium",
                "Potassium": "potassium",
        "Cholesterol": "cholesterol",
        "Creatinine": "creatinine",
    }

    # Check if any parameters are valid (not None)
    all_fields = [
        'hemoglobin', 'rbc', 'wbc', 'platelets', 'hematocrit', 'mcv', 'mch', 'mchc', 'rdw',
        'neutrophils', 'lymphocytes', 'monocytes', 'eosinophils', 'basophils',
        'blood_sugar', 'cholesterol', 'creatinine', 'uric_acid', 'urea',
        'bilirubin_total', 'bilirubin_direct', 'bilirubin_indirect',
        'sgpt', 'sgot', 'alp', 'esr', 'crp'
    ]
    valid_count = sum(1 for field in all_fields if getattr(report, field) is not None)

    if valid_count == 0:
        # Insufficient data
        ml_result = {
            "prediction": "Insufficient data",
            "confidence": "N/A",
            "risk_color": "gray",
            "field_tips": {},
            "general_recommendation": "Unable to analyze. No valid parameters were extracted from the report. Please upload a clear and valid medical report.",
        }
        overall_recommendation = "Unable to analyze. No valid parameters were extracted from the report. Please upload a clear and valid medical report."
        field_data = []  # Do not show table for insufficient data
    else:
        # Valid, run ML prediction
        ml_result = run_ml_prediction(report)

    # build extracted dict from stored fields (some may be null)
    extracted = {
        # CBC
        "Hemoglobin": report.hemoglobin,
        "RBC": report.rbc,
        "WBC Count": report.wbc,
        "Platelet Count": report.platelets,
        "Hematocrit": report.hematocrit,
        "MCV": report.mcv,
        "MCH": report.mch,
        "MCHC": report.mchc,
        "RDW": report.rdw,
        "Neutrophils": report.neutrophils,
        "Lymphocytes": report.lymphocytes,
        "Monocytes": report.monocytes,
        "Eosinophils": report.eosinophils,
        "Basophils": report.basophils,

        # Metabolic
        "Blood Sugar": report.blood_sugar,
        "Sodium": report.sodium if hasattr(report, "sodium") else None,
        "Potassium": report.potassium if hasattr(report, "potassium") else None,
        "Cholesterol": report.cholesterol,
        "Creatinine": report.creatinine,
        "Uric Acid": report.uric_acid,
        "Urea": report.urea,
        "Bilirubin Total": report.bilirubin_total,
        "Bilirubin Direct": report.bilirubin_direct,
        "Bilirubin Indirect": report.bilirubin_indirect,
        "SGPT (ALT)": report.sgpt,
        "SGOT (AST)": report.sgot,
        "ALP": report.alp,

        # Inflammatory
        "ESR": report.esr,
        "CRP": report.crp,

        # Prediction
        "Prediction": report.prediction,
    }



    # Units for display
    units = {
        "Hemoglobin": "g/dL",
        "RBC": "million/µL",
        "WBC Count": "/µL",
        "Platelet Count": "/µL",
        "Hematocrit": "%",
        "MCV": "fL",
        "MCH": "pg",
        "MCHC": "g/dL",
        "RDW": "%",
        "Neutrophils": "%",
        "Lymphocytes": "%",
        "Monocytes": "%",
        "Eosinophils": "%",
        "Basophils": "%",
        "Blood Sugar": "mg/dL",
        "Sodium": "mEq/L",
        "Potassium": "mEq/L",
        "Cholesterol": "mg/dL",
        "Creatinine": "mg/dL",
        "Uric Acid": "mg/dL",
        "Urea": "mg/dL",
        "Bilirubin Total": "mg/dL",
        "Bilirubin Direct": "mg/dL",
        "Bilirubin Indirect": "mg/dL",
        "SGPT (ALT)": "U/L",
        "SGOT (AST)": "U/L",
        "ALP": "U/L",
        "ESR": "mm/hr",
        "CRP": "mg/L",
    }

    # Build field_data list for template with clinical validation and recommendations
    field_data = []
    gender = getattr(report.user.profile, "gender", "").lower() if hasattr(report.user, "profile") else ""
    field_tips = ml_result.get("field_tips", {})
    for key, value in extracted.items():
        if key == "Prediction":
            continue
        if value is None:
            display_value = "--"
            status = "Not Available"
            recommendation = ""
        else:
            display_value = value
            status = "Unknown"
            recommendation = ""
            # Determine range based on gender if applicable
            if key in REFERENCE_RANGES:
                ref = REFERENCE_RANGES[key]
                if isinstance(ref, dict):
                    # gender specific
                    low, high = ref.get(gender, (None, None))
                else:
                    low, high = ref
                if low is not None and high is not None:
                    if value < low:
                        status = "Low"
                    elif value > high:
                        status = "High"
                    else:
                        status = "Normal"
                else:
                    status = "Unknown"
            else:
                status = "Unknown"

            # Generate recommendation only for Low or High
            if status in ["Low", "High"]:
                if key in field_tips:
                    recommendation = field_tips[key]
                else:
                    # Fallback to FIELD_TIPS
                    if status == "Low":
                        recommendation = FIELD_TIPS.get(key, {}).get("low", "")
                    elif status == "High":
                        recommendation = FIELD_TIPS.get(key, {}).get("high", "")
                    else:
                        recommendation = ""

        field_data.append({
            "key": key,
            "value": display_value,
            "unit": units.get(key, ""),
            "status": status,
            "recommendation": recommendation,
        })

    # Determine overall prediction recommendation severity
    abnormal_count = sum(1 for f in field_data if f["status"] in ["Low", "High"])
    missing_count = sum(1 for f in field_data if f["value"] == "--")
    pred_str = str(ml_result.get("prediction", "")).lower()
    conf_val = ml_result.get("confidence", 100)
    
    if conf_val < 60:
        overall_recommendation = "Results may be incomplete. Interpret cautiously."
    elif abnormal_count == 0:
        overall_recommendation = "Your report shows normal values. Continue maintaining a healthy lifestyle."
    elif pred_str == "mostly normal" or abnormal_count <= 2:
        overall_recommendation = "Minor variation detected. Monitor and maintain healthy lifestyle."
    elif pred_str == "needs attention" and abnormal_count > 3:
        overall_recommendation = "Seek medical attention immediately."
    else:
        overall_recommendation = "Consult doctor if symptoms persist."

    return render(request, "report_result.html", {
        "extracted": extracted,
        "field_data": field_data,
        "uploaded_at": report.uploaded_at,
        "report": report,
        "ml_result": ml_result,
        "overall_recommendation": overall_recommendation,
        "group_predictions": ml_result.get("group_predictions", {}),
    })


@login_required
def report_history(request):
    reports = Report.objects.filter(user=request.user).order_by('-uploaded_at')

    # Get last 5 reports for averages (or all if fewer)
    last_five = reports[:5]

    # Define all numeric fields
    numeric_fields = [
        'hemoglobin','rbc','wbc','platelets','hematocrit','mcv','mch','mchc','rdw',
        'neutrophils','lymphocytes','monocytes','eosinophils','basophils',
        'blood_sugar','cholesterol','creatinine','uric_acid','urea','sodium','potassium','bilirubin_total',
        'bilirubin_direct','bilirubin_indirect','sgpt','sgot','alp','esr','crp'
    ]

    # Compute averages for summary (average of non-null values in last 5 reports)
    summary_data = []
    all_fields = {field: {'label': field.replace('_',' ').title(), 'unit': '', 'icon': 'vial'}
                  for field in numeric_fields}

    # Customize units/icons for some fields if needed
    units = {
        'hemoglobin': 'g/dL', 'wbc': '/µL', 'rbc': '/µL', 'platelets': '/µL',
        'blood_sugar': 'mg/dL', 'cholesterol': 'mg/dL', 'creatinine': 'mg/dL',
        'sodium': 'mEq/L', 'potassium': 'mEq/L',
        'uric_acid': 'mg/dL', 'urea': 'mg/dL', 'bilirubin_total': 'mg/dL',
        'bilirubin_direct': 'mg/dL', 'bilirubin_indirect': 'mg/dL', 'sgpt': 'U/L',
        'sgot': 'U/L', 'alp': 'U/L', 'esr': 'mm/hr', 'crp': 'mg/L'
    }
    icons = {
        # CBC
        'hemoglobin': 'tint', 'rbc': 'tint', 'wbc': 'tint', 'platelets': 'tint',
        'hematocrit': 'tint', 'mcv': 'tint', 'mch': 'tint', 'mchc': 'tint', 'rdw': 'tint',
        'neutrophils': 'tint', 'lymphocytes': 'tint', 'monocytes': 'tint', 'eosinophils': 'tint', 'basophils': 'tint',
        # Metabolic
        'blood_sugar': 'heartbeat', 'cholesterol': 'heartbeat', 'creatinine': 'heartbeat',
        'uric_acid': 'heartbeat', 'urea': 'heartbeat', 'sodium': 'flask', 'potassium': 'flask', 'bilirubin_total': 'heartbeat',
        'bilirubin_direct': 'heartbeat', 'bilirubin_indirect': 'heartbeat', 'sgpt': 'heartbeat',
        'sgot': 'heartbeat', 'alp': 'heartbeat',
        # Inflammatory
        'esr': 'fire', 'crp': 'fire'
    }
    for field, unit in units.items():
        all_fields[field]['unit'] = unit
    for field, icon in icons.items():
        all_fields[field]['icon'] = icon

    for field in numeric_fields:
        values = [getattr(r, field) for r in last_five if getattr(r, field) is not None]
        avg = round(sum(values) / len(values), 2) if values else 0.0
        summary_data.append({
            'field': field,
            'label': all_fields[field]['label'],
            'unit': all_fields[field]['unit'],
            'icon': all_fields[field]['icon'],
            'value': avg
        })

    # Get latest report for charts
    latest = reports.first()

    # Define which fields go to chart, table (summary uses summary_data list)
    chart_fields = all_fields
    table_fields = all_fields

    # Serialize reports for JS
    reports_list = []
    for r in reports:
        reports_list.append({
            'id': r.id,
            'uploaded_at': r.uploaded_at.strftime('%Y-%m-%d %H:%M'),
            **{field: getattr(r, field) for field in numeric_fields},
            'prediction': r.prediction or ''
        })
    reports_json = json.dumps(reports_list)

    context = {
        'reports': reports,
        'latest': latest,
        'summary_data': summary_data,
        'chart_fields': chart_fields,
        'table_fields': table_fields,
        'reports_json': reports_json,
        'chart_fields_json': json.dumps(chart_fields),
        'table_fields_json': json.dumps(table_fields)
    }

    return render(request, "report_history.html", context)


# ========= REPORT UPLOAD + OCR =========
@login_required
def upload_report(request):
    """
    Save uploaded file as Report, immediately extract text & numeric values,
    save them into the Report record and redirect to the detail page for that report.
    """
    if request.method == "POST":
        form = ReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.user = request.user
            report.save()  # save file and created_at

            # Extract text and values
            try:
                pdf_password = request.POST.get("pdf_password", "").strip() or None
                logger.info(f"Attempting to extract text from {report.file.path} with password: {bool(pdf_password)}")

                text, error_msg = extract_text_from_file(report.file.path, password=pdf_password)

                if error_msg:
                    logger.warning(f"Extraction failed for report {report.id}: {error_msg}")
                    messages.error(request, f"Error processing file: {error_msg}")
                    # Delete the invalid report object so we don't prefer it
                    report.delete()
                    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                        return JsonResponse({'success': False, 'errors': error_msg})
                    return render(request, "upload_report.html", {"form": form})

                # Debug logging for text extraction
                logger.info(f"Extracted text length for report {report.id}: {len(text)} characters")
                if text:
                    text_snippet = text[:1000].replace('\n', ' ').strip()
                    logger.info(f"Text snippet for report {report.id}: {text_snippet}...")
                else:
                    logger.warning(f"No text extracted for report {report.id}")

                extracted = extract_blood_values(text)
                logger.info(f"Extracted values for report {report.id}: {extracted}")

                # Log which parameters were successfully extracted
                extracted_params = [k for k, v in extracted.items() if v is not None]
                missing_params = [k for k, v in extracted.items() if v is None]
                logger.info(f"Successfully extracted parameters for report {report.id}: {extracted_params}")
                if missing_params:
                    logger.warning(f"Missing parameters for report {report.id}: {missing_params}")

                # Additional debug: check if text contains expected patterns
                if not extracted_params:
                    logger.warning(f"No parameters extracted. Checking for common patterns in text...")
                    # Check for some common patterns
                    hemoglobin_match = re.search(r'hemoglobin[:\s]*([\d.]+)', text, re.IGNORECASE)
                    if hemoglobin_match:
                        logger.info(f"Found hemoglobin pattern in text: {hemoglobin_match.group(0)}")
                    else:
                        logger.warning("No hemoglobin pattern found in text")

            except Exception as e:
                logger.exception(f"Failed to extract text for report {report.id}: {e}")
                extracted = {}

            # Mapping dict to match model fields
            field_map = {
                "Hemoglobin": "hemoglobin",
                "RBC": "rbc",
                "WBC Count": "wbc",
                "Platelet Count": "platelets",
                "Hematocrit": "hematocrit",
                "MCV": "mcv",
                "MCH": "mch",
                "MCHC": "mchc",
                "RDW": "rdw",
                "Neutrophils": "neutrophils",
                "Lymphocytes": "lymphocytes",
                "Monocytes": "monocytes",
                "Eosinophils": "eosinophils",
                "Basophils": "basophils",
                "Blood Sugar": "blood_sugar",
                "Sodium": "sodium",
                "Potassium": "potassium",
                "Cholesterol": "cholesterol",
                "Creatinine": "creatinine",
                "Uric Acid": "uric_acid",
                "Urea": "urea",
                "Bilirubin Total": "bilirubin_total",
                "Bilirubin Direct": "bilirubin_direct",
                "Bilirubin Indirect": "bilirubin_indirect",
                "SGPT (ALT)": "sgpt",
                "SGOT (AST)": "sgot",
                "ALP": "alp",
                "ESR": "esr",
                "CRP": "crp",
            }

            for key, val in extracted.items():
                if key in field_map and val is not None:
                    setattr(report, field_map[key], val["value"])

            # Build a concise summary string (first few key values)
            summary_parts = []
            for k in ["hemoglobin","wbc","cholesterol","blood_sugar"]:
                v = getattr(report, k)
                if v is not None:
                    summary_parts.append(f"{k.capitalize()}: {v}")
            report.summary = ", ".join(summary_parts) if summary_parts else ""

            # Run prediction now that numeric fields are set
            ml_result = run_ml_prediction(report)
            report.prediction = ml_result['prediction']

            report.save()

            # store last extracted in session for possible frontend display (optional)
            request.session['extracted'] = extracted

            # Check if AJAX request
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'report_id': report.id})
            else:
                return redirect("report_detail", report_id=report.id)
        else:
            logger.warning("Upload form invalid: %s", form.errors)
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': form.errors})
    else:
        form = ReportForm()
    return render(request, "upload_report.html", {"form": form})


def extract_text_from_file(filepath, password=None):
    """
    Extract text from PDFs (handles locked/encrypted files) or images with layout preservation.
    Returns: (text, error_message)
    """
    try:
        # ---- Handle PDF files ----
        if filepath.lower().endswith(".pdf"):
            logger.info(f"Opening PDF file: {filepath}")
            try:
                doc = fitz.open(filepath)
            except Exception as e:
                return None, f"Could not open PDF. Corrupt file? ({str(e)})"

            if doc.needs_pass:
                logger.info(f"PDF {filepath} is encrypted, trying to unlock...")
                unlocked = False
                if password and doc.authenticate(password):
                    unlocked = True
                if not unlocked:
                    common_passwords = ["0000", "1234", "9999", "9081"]
                    for p in common_passwords:
                        if doc.authenticate(p):
                            unlocked = True
                            break
                if not unlocked:
                    return None, "This PDF is password protected. Please enter the password."

            text_parts = []
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                # Layout-aware extraction
                words = page.get_text("words")
                if words:
                    # sort by y0, then x0
                    words.sort(key=lambda w: (w[1], w[0]))
                    lines = []
                    current_line = []
                    last_y = -1
                    for w in words:
                        x0, y0, _, _, text_w = w[:5]
                        if last_y == -1 or abs(y0 - last_y) < 5:
                            current_line.append((x0, text_w))
                            if last_y == -1: last_y = y0
                        else:
                            current_line.sort(key=lambda x: x[0])
                            lines.append(" ".join([x[1] for x in current_line]))
                            current_line = [(x0, text_w)]
                            last_y = y0
                    if current_line:
                        current_line.sort(key=lambda x: x[0])
                        lines.append(" ".join([x[1] for x in current_line]))
                    
                    page_text = "\n".join(lines)
                    text_parts.append(page_text)
                else:
                    # OCR fallback
                    pix = page.get_pixmap()
                    img = Image.open(io.BytesIO(pix.tobytes(output="png"))).convert("RGB")
                    
                    # layout aware OCR using PyTesseract image_to_data
                    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
                    words_ocr = []
                    for i in range(len(data['text'])):
                        if int(data['conf'][i]) > 10 and data['text'][i].strip():
                            words_ocr.append((data['top'][i], data['left'][i], data['text'][i]))
                    words_ocr.sort(key=lambda w: w[0])
                    lines_ocr = []
                    current_line_ocr = []
                    last_y_ocr = -1
                    for y, x, text_w in words_ocr:
                        if last_y_ocr == -1 or abs(y - last_y_ocr) < 15:
                            current_line_ocr.append((x, text_w))
                            if last_y_ocr == -1: last_y_ocr = y
                        else:
                            current_line_ocr.sort(key=lambda item: item[0])
                            lines_ocr.append(" ".join([item[1] for item in current_line_ocr]))
                            current_line_ocr = [(x, text_w)]
                            last_y_ocr = y
                    if current_line_ocr:
                         current_line_ocr.sort(key=lambda item: item[0])
                         lines_ocr.append(" ".join([item[1] for item in current_line_ocr]))
                    text_parts.append("\n".join(lines_ocr))

            full_text = "\n".join(text_parts)
            if not full_text.strip():
                return None, "No text could be extracted from this PDF. It might be empty or scanned poorly."
            return full_text, None

        # ---- Handle image files ----
        else:
            logger.info(f"Processing image file: {filepath}")
            img = Image.open(filepath).convert("RGB")
            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            words = []
            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 10 and data['text'][i].strip():
                    words.append((data['top'][i], data['left'][i], data['text'][i]))
            
            words.sort(key=lambda w: w[0])
            lines = []
            current_line = []
            last_y = -1
            for y, x, text_w in words:
                if last_y == -1 or abs(y - last_y) < 15:
                    current_line.append((x, text_w))
                    if last_y == -1: last_y = y
                else:
                    current_line.sort(key=lambda item: item[0])
                    lines.append(" ".join([item[1] for item in current_line]))
                    current_line = [(x, text_w)]
                    last_y = y
            if current_line:
                 current_line.sort(key=lambda item: item[0])
                 lines.append(" ".join([item[1] for item in current_line]))
                 
            text = "\n".join(lines)
            if not text.strip():
                return None, "No text could be extracted from this image."
            return text, None

    except Exception as e:
        logger.exception(f"Error extracting text from {filepath}: {e}")
        return None, f"Extraction error: {str(e)}"


def extract_blood_values(text):
    """
    Advanced robust line-by-line extraction.
    Returns: a dict mapping parameter keys to {"value": float, "unit": None, "reference": None} or None.
    """
    alternates = {
        "Hemoglobin": ["HEMOGLOBIN", "HAEMOGLOBIN", "HB", "HGB"],
        "RBC": ["RED BLOOD CELL COUNT", "RBC COUNT", "RBC"],
        "WBC Count": ["WHITE BLOOD CELL COUNT", "TOTAL LEUCOCYTE COUNT", "TLC", "Total Leucocyte Count (TLC)", "WBC COUNT", "WBC"],
        "Platelet Count": ["PLATELET COUNT", "PLATELET"],
        "Hematocrit": ["PACKED CELL VOLUME", "HEMATOCRIT", "PCV", "HCT"],
        "MCV": ["MEAN CORPUSCULAR VOLUME", "MCV"],
        "MCH": ["MEAN CORPUSCULAR HEMOGLOBIN", "MCH"],
        "MCHC": ["MEAN CORPUSCULAR HEMOGLOBIN CONCENTRATION", "MCHC"],
        "RDW": ["RED CELL DISTRIBUTION WIDTH", "RDW"],
        "Neutrophils": ["NEUTROPHILS", "NEUTROPHIL"],
        "Lymphocytes": ["LYMPHOCYTES", "LYMPHOCYTE"],
        "Monocytes": ["MONOCYTES", "MONOCYTE"],
        "Eosinophils": ["EOSINOPHILS", "EOSINOPHIL"],
        "Basophils": ["BASOPHILS", "BASOPHIL"],
        "Blood Sugar": ["FASTING BLOOD SUGAR", "BLOOD GLUCOSE", "BLOOD SUGAR", "GLUCOSE RANDOM", "RBS", "FBS", "GLUCOSE FASTING", "GLUCOSE"],
        "Cholesterol": ["CHOLESTEROL TOTAL", "CHOLESTEROL - LDL", "CHOLESTEROL", "LDL", "HDL"],
        "Creatinine": ["SERUM CREATININE", "CREATININE; SERUM", "CREATININE"],
        "Uric Acid": ["SERUM URIC ACID", "URIC ACID"],
        "Urea": ["BLOOD UREA", "UREA NITROGEN", "UREA; SERUM", "UREA (BLOOD)", "UREA"],
        "Sodium": ["SODIUM;SERUM", "SODIUM ;SERUM", "SODIUM (NA)", "SODIUM"],
        "Potassium": ["POTASSIUM;SERUM", "POTASSIUM ;SERUM", "POTASSIUM (K)", "POTASSIUM"],
        "Bilirubin Total": ["TOTAL BILIRUBIN", "BILIRUBIN TOTAL", "BILIRUBIN, TOTAL"],
        "Bilirubin Direct": ["DIRECT BILIRUBIN", "BILIRUBIN DIRECT", "BILIRUBIN, DIRECT"],
        "Bilirubin Indirect": ["INDIRECT BILIRUBIN", "BILIRUBIN INDIRECT", "BILIRUBIN, INDIRECT"],
        "SGPT (ALT)": ["ALANINE AMINOTRANSFERASE", "SGPT", "ALT"],
        "SGOT (AST)": ["ASPARTATE AMINOTRANSFERASE", "SGOT", "AST"],
        "ALP": ["ALKALINE PHOSPHATASE", "ALP"],
        "TSH": ["THYROID STIMULATING HORMONE", "TSH"],
        "ESR": ["ERYTHROCYTE SEDIMENTATION RATE", "ESR"],
        "CRP": ["C-REACTIVE PROTEIN", "CRP"],
    }
    
    valid_ranges = {
        "Hemoglobin": (2, 25), "RBC": (1, 15), "WBC Count": (500, 500000),
        "Platelet Count": (1000, 2000000), "Hematocrit": (10, 75), "MCV": (50, 150),
        "MCH": (15, 45), "MCHC": (20, 50), "RDW": (5, 30),
        "Neutrophils": (0, 100), "Lymphocytes": (0, 100), "Monocytes": (0, 100),
        "Eosinophils": (0, 100), "Basophils": (0, 100), "Blood Sugar": (10, 1000),
        "Cholesterol": (30, 800), "Creatinine": (0.1, 20), "Uric Acid": (1, 25),
        "Urea": (2, 200), "Sodium": (100, 180), "Potassium": (1.0, 9.0),
        "Bilirubin Total": (0, 30), "Bilirubin Direct": (0, 20),
        "Bilirubin Indirect": (0, 20), "SGPT (ALT)": (0, 2000), "SGOT (AST)": (0, 2000),
        "ALP": (10, 2500), "ESR": (0, 200), "CRP": (0, 500), "TSH": (0.001, 150)
    }

    # Common explanation words that indicate we should NOT match a line as a result
    EXPLANATION_KEYWORDS = [
        "NORMALLY", "MEASURES", "INDICATES", "DECREAS", "INCREAS", "CLINICAL", "DIAGNOSTIC", 
        "STANDARD METHOD", "IS USED TO", "PRESENCE OF", "ASSOCIATED WITH", "CONDITIONS", 
        "LEVELS ARE", "PATIENT NAME", "CLIENT PATIENT", "REFERED BY", "DOCTOR", "LAB SUPERVISIOR",
        "BIOCHEMIST", "TECHNOLOGIST", "INTERPRETATION"
    ]

    values = {k: None for k in alternates.keys()}
    if not text:
        return values

    all_alts = []
    for k, v_list in alternates.items():
        for v in v_list:
            all_alts.append((v, k))
    
    # match longest names first 
    all_alts.sort(key=lambda x: len(x[0]), reverse=True)

    lines = text.split("\n")
    for i, line in enumerate(lines):
        line_upper = line.upper().strip()
        if not line_upper:
            continue
            
        # Ignore if line contains explanation keywords
        if any(kw in line_upper for kw in EXPLANATION_KEYWORDS):
            continue

        best_key = None
        matched_phrase = None
        for alt_upper, key in all_alts:
            if re.search(r'\b' + re.escape(alt_upper) + r'\b', line_upper) or (len(alt_upper)>3 and alt_upper in line_upper):
                best_key = key
                matched_phrase = alt_upper
                break
        
        if best_key and values[best_key] is None:
            # remove the matched parameter to isolate the numbers
            rem_line = re.sub(re.escape(matched_phrase), "", line_upper, count=1, flags=re.IGNORECASE).strip()
            # Find possible numeric values, replacing commas for formats like "4,800"
            numbers = re.findall(r"\b(?:\d+\.\d+|\d+)\b", rem_line.replace(",", ""))
            
            # Lookahead securely 
            if not numbers:
                # ONLY look ahead if the line itself is short and simple (not an explanation sentence)
                words_rem = rem_line.split()
                if len(rem_line) < 30 and len(words_rem) < 4:
                    lookahead = ""
                    # line i+1
                    if i + 1 < len(lines):
                        next_line = lines[i+1].upper().strip()
                        # Do not look ahead into lines containing explanation keywords
                        if not any(kw in next_line for kw in EXPLANATION_KEYWORDS):
                            has_other_param = False
                            for alt_u, check_key in all_alts:
                                if check_key != best_key and (re.search(r'\b' + re.escape(alt_u) + r'\b', next_line) or (len(alt_u)>3 and alt_u in next_line)):
                                    has_other_param = True
                                    break
                            if not has_other_param:
                                lookahead += " " + lines[i+1]
                                # line i+2
                                if i + 2 < len(lines):
                                    next2_line = lines[i+2].upper().strip()
                                    if not any(kw in next2_line for kw in EXPLANATION_KEYWORDS):
                                        has_other_param2 = False
                                        for alt_u, check_key in all_alts:
                                            if check_key != best_key and (re.search(r'\b' + re.escape(alt_u) + r'\b', next2_line) or (len(alt_u)>3 and alt_u in next2_line)):
                                                has_other_param2 = True
                                                break
                                        if not has_other_param2:
                                            lookahead += " " + lines[i+2]
                    
                    numbers = re.findall(r"\b(?:\d+\.\d+|\d+)\b", lookahead.replace(",", ""))

            for num_str in numbers:
                try:
                    val = float(num_str)
                    min_val, max_val = valid_ranges.get(best_key, (0, 1000000))
                    
                    if min_val <= val <= max_val:
                        values[best_key] = {"value": val, "unit": None, "reference": None}
                        break
                except ValueError:
                    continue

    return values


# ========= ADMIN VIEWS =========
def is_admin(user):
    return user.is_staff or user.is_superuser


@user_passes_test(is_admin)
def admin_dashboard(request):
    total_users = User.objects.count()
    total_reports = Report.objects.count()
    latest_report = Report.objects.order_by("-uploaded_at").first()
    reports = Report.objects.select_related("user").order_by("-uploaded_at")
    users = User.objects.all().order_by("-date_joined")

    return render(request, "admin_dashboard.html", {
        "total_users": total_users,
        "total_reports": total_reports,
        "latest_report": latest_report,
        "reports": reports,
        "users": users,
    })


@user_passes_test(is_admin)
def toggle_user_status(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.is_superuser:
        messages.error(request, "You cannot suspend an Admin account.")
    else:
        user.is_active = not user.is_active
        user.save()
    return redirect("admin_dashboard")


@user_passes_test(is_admin)
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.is_superuser:
        messages.error(request, "You cannot delete an Admin account.")
    else:
        user.delete()
        messages.success(request, f"User {user.username} has been deleted.")
    return redirect("admin_dashboard")


@user_passes_test(is_admin)
def export_reports_csv(request):
    reports = Report.objects.all()
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="reports.csv"'

    writer = csv.writer(response)
    header = ["ID", "User", "File", "Uploaded At",
        "Hemoglobin","RBC","WBC","Platelets","Hematocrit","MCV","MCH","MCHC","RDW",
        "Neutrophils","Lymphocytes","Monocytes","Eosinophils","Basophils",
        "Blood Sugar","Cholesterol","Creatinine","Uric Acid","Urea",
        "Bilirubin Total","Bilirubin Direct","Bilirubin Indirect",
        "SGPT (ALT)","SGOT (AST)","ALP","ESR","CRP","Prediction"
    ]
    writer.writerow(header)

    for report in reports:
        row = [
            report.id,
            report.user.username,
            report.file.name if report.file else "",
            report.uploaded_at.strftime("%Y-%m-%d %H:%M") if report.uploaded_at else "",
            report.hemoglobin, report.rbc, report.wbc, report.platelets, report.hematocrit,
            report.mcv, report.mch, report.mchc, report.rdw,
            report.neutrophils, report.lymphocytes, report.monocytes, report.eosinophils, report.basophils,
            report.blood_sugar, report.cholesterol, report.creatinine, report.uric_acid, report.urea,
            report.bilirubin_total, report.bilirubin_direct, report.bilirubin_indirect,
            report.sgpt, report.sgot, report.alp, report.esr, report.crp,
            report.prediction,
        ]
        writer.writerow(row)

    return response



# ========= ADMIN ANALYTICS VIEW =========
@user_passes_test(is_admin)
def admin_report_detail(request, report_id):
    """
    Admin view for a specific report detail.
    """
    report = get_object_or_404(Report, id=report_id)

    # build extracted dict from stored fields (some may be null)
    extracted = {
        # CBC
        "Hemoglobin": report.hemoglobin,
        "RBC": report.rbc,
        "WBC Count": report.wbc,
        "Platelet Count": report.platelets,
        "Hematocrit": report.hematocrit,
        "MCV": report.mcv,
        "MCH": report.mch,
        "MCHC": report.mchc,
        "RDW": report.rdw,
        "Neutrophils": report.neutrophils,
        "Lymphocytes": report.lymphocytes,
        "Monocytes": report.monocytes,
        "Eosinophils": report.eosinophils,
        "Basophils": report.basophils,

        # Metabolic
        "Blood Sugar": report.blood_sugar,
        "Sodium": report.sodium if hasattr(report, "sodium") else None,
        "Potassium": report.potassium if hasattr(report, "potassium") else None,
        "Cholesterol": report.cholesterol,
        "Creatinine": report.creatinine,
        "Uric Acid": report.uric_acid,
        "Urea": report.urea,
        "Bilirubin Total": report.bilirubin_total,
        "Bilirubin Direct": report.bilirubin_direct,
        "Bilirubin Indirect": report.bilirubin_indirect,
        "SGPT (ALT)": report.sgpt,
        "SGOT (AST)": report.sgot,
        "ALP": report.alp,

        # Inflammatory
        "ESR": report.esr,
        "CRP": report.crp,

        # Prediction
        "Prediction": report.prediction,
    }

    # Normal ranges (general adult ranges; adjust for age/gender if needed)
    normal_ranges = {
        "Hemoglobin": [12, 17],  # g/dL
        "RBC": [4.5, 5.9],  # million/µL
        "WBC Count": [4000, 11000],  # /µL
        "Platelet Count": [150000, 450000],  # /µL
        "Hematocrit": [36, 50],  # %
        "MCV": [80, 100],  # fL
        "MCH": [27, 33],  # pg
        "MCHC": [32, 36],  # g/dL
        "RDW": [11, 15],  # %
        "Neutrophils": [40, 70],  # %
        "Lymphocytes": [20, 40],  # %
        "Monocytes": [2, 8],  # %
        "Eosinophils": [1, 6],  # %
        "Basophils": [0, 1],  # %
        "Blood Sugar": [70, 160],  # mg/dL (fasting)
        "Cholesterol": [0, 200],  # mg/dL
        "Creatinine": [0.6, 1.3],  # mg/dL
        "Uric Acid": [3.5, 7.2],  # mg/dL
        "Urea": [10, 50],  # mg/dL
        "Bilirubin Total": [0, 1.2],  # mg/dL
        "Bilirubin Direct": [0, 0.3],  # mg/dL
        "Bilirubin Indirect": [0, 0.9],  # mg/dL
        "SGPT (ALT)": [7, 56],  # U/L
        "SGOT (AST)": [10, 40],  # U/L
        "ALP": [44, 147],  # U/L
        "ESR": [0, 20],  # mm/hr
        "CRP": [0, 5],  # mg/L
    }

    # Units for display
    units = {
        "Hemoglobin": "g/dL",
        "RBC": "million/µL",
        "WBC Count": "/µL",
        "Platelet Count": "/µL",
        "Hematocrit": "%",
        "MCV": "fL",
        "MCH": "pg",
        "MCHC": "g/dL",
        "RDW": "%",
        "Neutrophils": "%",
        "Lymphocytes": "%",
        "Monocytes": "%",
        "Eosinophils": "%",
        "Basophils": "%",
        "Blood Sugar": "mg/dL",
        "Sodium": "mEq/L",
        "Potassium": "mEq/L",
        "Cholesterol": "mg/dL",
        "Creatinine": "mg/dL",
        "Uric Acid": "mg/dL",
        "Urea": "mg/dL",
        "Bilirubin Total": "mg/dL",
        "Bilirubin Direct": "mg/dL",
        "Bilirubin Indirect": "mg/dL",
        "SGPT (ALT)": "U/L",
        "SGOT (AST)": "U/L",
        "ALP": "U/L",
        "ESR": "mm/hr",
        "CRP": "mg/L",
    }

    # Build field_data list for template
    field_data = []
    for key, value in extracted.items():
        if key == "Prediction":
            continue
        status = "unknown"
        if value is not None:
            rng = normal_ranges.get(key)
            if rng:
                if value >= rng[0] and value <= rng[1]:
                    status = "normal"
                else:
                    status = "abnormal"
        else:
            status = "na"
        field_data.append({
            "key": key,
            "value": value,
            "unit": units.get(key, ""),
            "status": status,
        })

    return render(request, "admin_report_detail.html", {
        "extracted": extracted,
        "field_data": field_data,
        "uploaded_at": report.uploaded_at,
        "report": report,
    })


@user_passes_test(is_admin)
def admin_analytics(request):
    """
    Shows a dashboard summary and visual analytics for ALL uploaded reports,
    similar to report_history but for admin side.
    """
    reports = Report.objects.all().order_by('-uploaded_at')

    # Take last 5 reports globally for averages
    last_five = reports[:5]

    # All numeric fields
    numeric_fields = [
        'hemoglobin','rbc','wbc','platelets','hematocrit','mcv','mch','mchc','rdw',
        'neutrophils','lymphocytes','monocytes','eosinophils','basophils',
        'blood_sugar','cholesterol','creatinine','uric_acid','urea','sodium','potassium','bilirubin_total',
        'bilirubin_direct','bilirubin_indirect','sgpt','sgot','alp','esr','crp'
    ]

    # Normal ranges (general adult ranges; adjust for age/gender if needed)
    normal_ranges = {
        "hemoglobin": [12, 17],  # g/dL
        "rbc": [4.5, 5.9],  # million/µL
        "wbc": [4000, 11000],  # /µL
        "platelets": [150000, 450000],  # /µL
        "hematocrit": [36, 50],  # %
        "mcv": [80, 100],  # fL
        "mch": [27, 33],  # pg
        "mchc": [32, 36],  # g/dL
        "rdw": [11, 15],  # %
        "neutrophils": [40, 70],  # %
        "lymphocytes": [20, 40],  # %
        "monocytes": [2, 8],  # %
        "eosinophils": [1, 6],  # %
        "basophils": [0, 1],  # %
        "blood_sugar": [70, 160],  # mg/dL (fasting)
        "sodium": [135, 148],
        "potassium": [3.5, 5.3],
        "cholesterol": [0, 200],  # mg/dL
        "creatinine": [0.6, 1.3],  # mg/dL
        "uric_acid": [3.5, 7.2],  # mg/dL
        "urea": [18, 55],  # mg/dL
        "bilirubin_total": [0, 1.2],  # mg/dL
        "bilirubin_direct": [0, 0.3],  # mg/dL
        "bilirubin_indirect": [0, 0.9],  # mg/dL
        "sgpt": [7, 56],  # U/L
        "sgot": [10, 40],  # U/L
        "alp": [44, 147],  # U/L
        "esr": [0, 20],  # mm/hr
        "crp": [0, 5],  # mg/L
    }

    # Compute avg_all
    avg_all = {}
    for field in numeric_fields:
        values = [getattr(r, field) for r in reports if getattr(r, field) is not None]
        avg_all[field] = round(sum(values) / len(values), 2) if values else 0.0

    # Compute avg_last5
    avg_last5 = {}
    for field in numeric_fields:
        values = [getattr(r, field) for r in last_five if getattr(r, field) is not None]
        avg_last5[field] = round(sum(values) / len(values), 2) if values else 0.0

    # Compute doughnut_payload
    doughnut_payload = {}
    for field in numeric_fields:
        rng = normal_ranges.get(field)
        if rng:
            normal_count = sum(1 for r in reports if getattr(r, field) is not None and rng[0] <= getattr(r, field) <= rng[1])
            abnormal_count = sum(1 for r in reports if getattr(r, field) is not None) - normal_count
        else:
            normal_count = len([r for r in reports if getattr(r, field) is not None])
            abnormal_count = 0
        doughnut_payload[field] = {
            'avg': avg_all[field],
            'labels': ['Normal', 'Abnormal'],
            'data': [normal_count, abnormal_count]
        }

    # Parameters list for template loops (25 key parameters, excluding ESR/CRP)
    parameters = [
        ("hemoglobin","Hemoglobin"),("rbc","RBC"),("wbc","WBC"),("platelets","Platelet Count"),
        ("hematocrit","Hematocrit"),("mcv","MCV"),("mch","MCH"),("mchc","MCHC"),("rdw","RDW"),
        ("neutrophils","Neutrophils"),("lymphocytes","Lymphocytes"),("monocytes","Monocytes"),("eosinophils","Eosinophils"),("basophils","Basophils"),
        ("blood_sugar","Blood Sugar"),("cholesterol","Cholesterol"),("creatinine","Creatinine"),("uric_acid","Uric Acid"),("urea","Urea"),
        ("bilirubin_total","Bilirubin Total"),("bilirubin_direct","Bilirubin Direct"),("bilirubin_indirect","Bilirubin Indirect"),
        ("sgot","SGOT"),("sgpt","SGPT"),("alp","ALP")
    ]

    # Recent reports
    recent_reports = reports[:10]

    # Totals
    total_reports = reports.count()
    total_users = User.objects.count()

    # Latest report for chart data
    latest = reports.first()

    # Convert to JSON
    reports_list = []
    for r in reports:
        reports_list.append({
            'id': r.id,
            'user': r.user.username,
            'uploaded_at': r.uploaded_at.strftime('%Y-%m-%d %H:%M'),
            **{field: getattr(r, field) for field in numeric_fields},
            'prediction': r.prediction or ''
        })
    reports_json = json.dumps(reports_list)

    context = {
        'total_reports': total_reports,
        'total_users': total_users,
        'avg_all': avg_all,
        'avg_last5': avg_last5,
        'doughnut_payload_json': json.dumps(doughnut_payload),
        'normal_ranges_json': json.dumps(normal_ranges),
        'recent_reports': recent_reports,
        'reports': reports,
        'latest': latest,
        'reports_json': reports_json,
        'chart_fields_json': json.dumps({f: f.replace('_',' ').title() for f in numeric_fields}),
        'parameters': parameters,
    }
    return render(request, "admin_analytics.html", context)
