import joblib
import numpy as np
import os
from django.conf import settings

# ✅ Load the model once at startup
MODEL_PATH = os.path.join(settings.BASE_DIR, "ml", "ml_model.pkl")
model = joblib.load(MODEL_PATH)

# ✅ Parameter groups for group-wise prediction
PARAMETER_GROUPS = {
    "Blood": ["Hemoglobin", "RBC", "WBC", "Platelets", "Hematocrit", "MCV", "MCH", "MCHC", "RDW"],
    "Liver": ["SGPT", "SGOT", "ALP", "Bilirubin_Total", "Bilirubin_Direct", "Bilirubin_Indirect"],
    "Kidney": ["Creatinine", "Urea", "Uric_Acid"],
    "Sugar/Metabolic": ["Blood_Sugar", "Cholesterol"],
    "Inflammatory": ["ESR", "CRP"]
}

# ✅ Normal ranges for blood parameters (approximate adult ranges)
normal_ranges = {
    "Hemoglobin": (12, 16),  # g/dL
    "RBC": (4.5, 5.9),  # million cells/mcL
    "WBC": (4000, 11000),  # thousand cells/mcL
    "Platelets": (150000, 450000),  # thousand/mcL
    "Hematocrit": (36, 46),  # %
    "MCV": (80, 100),  # fL
    "MCH": (27, 32),  # pg
    "MCHC": (32, 36),  # g/dL
    "RDW": (11.5, 14.5),  # %
    "Neutrophils": (40, 80),  # %
    "Lymphocytes": (20, 40),  # %
    "Monocytes": (2, 10),  # %
    "Eosinophils": (1, 6),  # %
    "Basophils": (0, 1),  # %
    "Blood_Sugar": (70, 160),
    "Sodium": (135, 148),
    "Potassium": (3.5, 5.3),  # mg/dL
    "Cholesterol": (0, 200),  # mg/dL
    "Creatinine": (0.6, 1.2),  # mg/dL
    "Uric_Acid": (3.5, 7.2),  # mg/dL
    "Urea": (18, 55),  # mg/dL
    "Bilirubin_Total": (0.3, 1.2),  # mg/dL
    "Bilirubin_Direct": (0, 0.3),  # mg/dL
    "Bilirubin_Indirect": (0.1, 1.0),  # mg/dL
    "SGPT": (7, 56),  # U/L
    "SGOT": (10, 40),  # U/L
    "ALP": (44, 147),  # U/L
    "ESR": (0, 30),  # mm/hr
    "CRP": (0, 3),  # mg/L
}

def run_ml_prediction(report):
    """
    Takes a Report object, extracts features in the exact order used during training,
    and returns a dictionary with prediction, confidence, risk_color, and field_tips.
    """
    try:
        # Get user gender for gender-specific ranges
        gender = getattr(report.user.profile, "gender", "").lower() if hasattr(report.user, "profile") else ""

        # Gender-specific normal ranges and defaults
        if gender == "male":
            normal_ranges = {
                "Hemoglobin": (13.5, 17.5),
                "RBC": (4.7, 6.1),
                "WBC": (4000, 11000),
                "Platelets": (150000, 450000),
                "Hematocrit": (38, 50),
                "MCV": (80, 100),
                "MCH": (27, 33),
                "MCHC": (32, 36),
                "RDW": (11.5, 14.5),
                "Neutrophils": (40, 80),
                "Lymphocytes": (20, 40),
                "Monocytes": (2, 8),
                "Eosinophils": (1, 6),
                "Basophils": (0, 1),
                "Blood_Sugar": (70, 160),
                "Sodium": (135, 148),
                "Potassium": (3.5, 5.3),
                "Cholesterol": (0, 200),
                "Creatinine": (0.6, 1.3),
                "Uric_Acid": (3.5, 7.2),
                "Urea": (18, 55),
                "Bilirubin_Total": (0.1, 1.2),
                "Bilirubin_Direct": (0, 0.3),
                "Bilirubin_Indirect": (0.1, 0.9),
                "SGPT": (7, 56),
                "SGOT": (10, 40),
                "ALP": (44, 147),
                "ESR": (0, 20),
                "CRP": (0, 10)
            }
            defaults = {
                "Hemoglobin": 15.5,
                "RBC": 5.4,
                "WBC": 7500.0,
                "Platelets": 300000.0,
                "Hematocrit": 44,
                "MCV": 90,
                "MCH": 30,
                "MCHC": 34,
                "RDW": 13,
                "Neutrophils": 50,
                "Lymphocytes": 30,
                "Monocytes": 5,
                "Eosinophils": 3.5,
                "Basophils": 0.5,
                "Blood_Sugar": 85,
                "Sodium": 140,
                "Potassium": 4.0,
                "Cholesterol": 100,
                "Creatinine": 0.95,
                "Uric_Acid": 5.35,
                "Urea": 35.0,
                "Bilirubin_Total": 0.65,
                "Bilirubin_Direct": 0.15,
                "Bilirubin_Indirect": 0.5,
                "SGPT": 31.5,
                "SGOT": 25,
                "ALP": 95.5,
                "ESR": 10,
                "CRP": 5
            }
        elif gender == "female":
            normal_ranges = {
                "Hemoglobin": (12, 15.5),
                "RBC": (4.2, 5.4),
                "WBC": (4000, 11000),
                "Platelets": (150000, 450000),
                "Hematocrit": (36, 44),
                "MCV": (80, 100),
                "MCH": (27, 33),
                "MCHC": (32, 36),
                "RDW": (11.5, 14.5),
                "Neutrophils": (40, 80),
                "Lymphocytes": (20, 40),
                "Monocytes": (2, 8),
                "Eosinophils": (1, 6),
                "Basophils": (0, 1),
                "Blood_Sugar": (70, 160),
                "Sodium": (135, 148),
                "Potassium": (3.5, 5.3),
                "Cholesterol": (0, 200),
                "Creatinine": (0.6, 1.3),
                "Uric_Acid": (3.5, 7.2),
                "Urea": (18, 55),
                "Bilirubin_Total": (0.1, 1.2),
                "Bilirubin_Direct": (0, 0.3),
                "Bilirubin_Indirect": (0.1, 0.9),
                "SGPT": (7, 56),
                "SGOT": (10, 40),
                "ALP": (44, 147),
                "ESR": (0, 20),
                "CRP": (0, 10)
            }
            defaults = {
                "Hemoglobin": 13.75,
                "RBC": 4.8,
                "WBC": 7500.0,
                "Platelets": 300000.0,
                "Hematocrit": 40,
                "MCV": 90,
                "MCH": 30,
                "MCHC": 34,
                "RDW": 13,
                "Neutrophils": 50,
                "Lymphocytes": 30,
                "Monocytes": 5,
                "Eosinophils": 3.5,
                "Basophils": 0.5,
                "Blood_Sugar": 85,
                "Sodium": 140,
                "Potassium": 4.0,
                "Cholesterol": 100,
                "Creatinine": 0.95,
                "Uric_Acid": 5.35,
                "Urea": 35.0,
                "Bilirubin_Total": 0.65,
                "Bilirubin_Direct": 0.15,
                "Bilirubin_Indirect": 0.5,
                "SGPT": 31.5,
                "SGOT": 25,
                "ALP": 95.5,
                "ESR": 10,
                "CRP": 5
            }
        else:
            # Default/general ranges
            normal_ranges = {
                "Hemoglobin": (12, 16),
                "RBC": (4.5, 5.9),
                "WBC": (4000, 11000),
                "Platelets": (150000, 450000),
                "Hematocrit": (36, 46),
                "MCV": (80, 100),
                "MCH": (27, 33),
                "MCHC": (32, 36),
                "RDW": (11.5, 14.5),
                "Neutrophils": (40, 80),
                "Lymphocytes": (20, 40),
                "Monocytes": (2, 8),
                "Eosinophils": (1, 6),
                "Basophils": (0, 1),
                "Blood_Sugar": (70, 160),
                "Sodium": (135, 148),
                "Potassium": (3.5, 5.3),
                "Cholesterol": (0, 200),
                "Creatinine": (0.6, 1.3),
                "Uric_Acid": (3.5, 7.2),
                "Urea": (18, 55),
                "Bilirubin_Total": (0.1, 1.2),
                "Bilirubin_Direct": (0, 0.3),
                "Bilirubin_Indirect": (0.1, 0.9),
                "SGPT": (7, 56),
                "SGOT": (10, 40),
                "ALP": (44, 147),
                "ESR": (0, 20),
                "CRP": (0, 10)
            }
            defaults = {
                "Hemoglobin": 14,
                "RBC": 5.2,
                "WBC": 7500.0,
                "Platelets": 300000.0,
                "Hematocrit": 41,
                "MCV": 90,
                "MCH": 30,
                "MCHC": 34,
                "RDW": 13,
                "Neutrophils": 50,
                "Lymphocytes": 30,
                "Monocytes": 5,
                "Eosinophils": 3.5,
                "Basophils": 0.5,
                "Blood_Sugar": 85,
                "Sodium": 140,
                "Potassium": 4.0,
                "Cholesterol": 100,
                "Creatinine": 0.95,
                "Uric_Acid": 5.35,
                "Urea": 35.0,
                "Bilirubin_Total": 0.65,
                "Bilirubin_Direct": 0.15,
                "Bilirubin_Indirect": 0.5,
                "SGPT": 31.5,
                "SGOT": 25,
                "ALP": 95.5,
                "ESR": 10,
                "CRP": 5
            }

        # Prepare features in dictionary, using defaults for missing values
        features_dict = {}
        for param, default in defaults.items():
            field_name = param.lower().replace('_', '_')
            value = getattr(report, field_name)
            features_dict[param] = value if value is not None else default

        # Calculate group-wise predictions
        group_predictions = {}
        for group_name, params in PARAMETER_GROUPS.items():
            available = [p for p in params if getattr(report, p.lower().replace('_', '_')) is not None]
            if not available:
                group_predictions[group_name] = {"prediction": "No data", "confidence": 0}
                continue
            abnormal_count = 0
            for p in available:
                value = getattr(report, p.lower().replace('_', '_'))
                low, high = normal_ranges[p]
                if value < low or value > high:
                    abnormal_count += 1
            total_available = len(available)
            if abnormal_count == 0:
                pred = "Normal"
            elif abnormal_count <= max(1, total_available * 0.5):
                pred = "Mild Abnormal"
            else:
                pred = "Abnormal"
            # Fix confidence calculation: if single abnormal field in single-field group, confidence = 100%
            if total_available == 1:
                conf = 100 if abnormal_count == 1 else 100
            else:
                conf = (total_available - abnormal_count) / total_available * 100
            group_predictions[group_name] = {"prediction": pred, "confidence": round(conf, 2)}

        # Determine overall prediction based on groups
        all_no_data = all(gp["prediction"] == "No data" for gp in group_predictions.values())
        if all_no_data:
            overall_pred = "Insufficient data"
            overall_conf = 0
        else:
            abnormal_groups = sum(1 for gp in group_predictions.values() if gp["prediction"] == "Abnormal")
            mild_groups = sum(1 for gp in group_predictions.values() if gp["prediction"] == "Mild Abnormal")
            
            # Count total individual abnormalities across all
            total_abnormal_params = 0
            for group_name, params in PARAMETER_GROUPS.items():
                for p in params:
                    if getattr(report, p.lower().replace('_', '_')) is not None:
                        val = getattr(report, p.lower().replace('_', '_'))
                        l, h = normal_ranges[p]
                        if val < l or val > h:
                            total_abnormal_params += 1

            if abnormal_groups > 0 and total_abnormal_params >= 3:
                overall_pred = "Needs Attention"
            elif abnormal_groups > 0 or mild_groups > 0 or total_abnormal_params > 0:
                overall_pred = "Mostly Normal"
            else:
                overall_pred = "Normal"
            
            # Base confidence from groups
            available_confs = [gp["confidence"] for gp in group_predictions.values() if gp["prediction"] != "No data"]
            overall_conf = round(sum(available_confs) / len(available_confs), 2) if available_confs else 0
            
            # Confidence Calculation Penalty
            extracted_count = sum(1 for param in defaults if getattr(report, param.lower().replace('_', '_')) is not None)
            total_params = len(defaults)
            missing_count = total_params - extracted_count
            
            if missing_count > 0:
                penalty = missing_count * 2
                overall_conf = max(10, overall_conf - penalty)
                if overall_conf >= 100:
                    overall_conf = 99

        # Use group-based prediction
        prediction = overall_pred
        confidence = overall_conf

        # Determine risk color and level based on prediction and confidence
        if str(prediction).lower() == "normal":
            risk_color = "green"
            risk_level = "Normal"
        elif str(prediction).lower() == "mostly normal":
            risk_color = "blue"
            risk_level = "Low Risk"
        elif str(prediction).lower() == "insufficient data":
            risk_color = "gray"
            risk_level = "Insufficient Data"
        else:
            # For "Needs Attention"
            if confidence > 80:
                risk_color = "orange"
                risk_level = "Medium Risk"
            else:
                risk_color = "red"
                risk_level = "High Risk"

        # Generate field tips for abnormal values
        field_tips = {}
        for param, value in features_dict.items():
            if param in normal_ranges:
                low, high = normal_ranges[param]
                if value < low:
                    field_tips[param] = f"Low {param.replace('_', ' ')} may indicate a potential health issue. Please consult your doctor."
                elif value > high:
                    field_tips[param] = f"High {param.replace('_', ' ')} may indicate a potential health issue. Please consult your doctor."
                else:
                    field_tips[param] = ""

        # General recommendation if prediction is abnormal
        general_recommendation = ""
        if confidence < 60 and str(prediction).lower() != "insufficient data":
            general_recommendation = "Results may be incomplete. Interpret cautiously."
        elif str(prediction).lower() == "insufficient data":
            general_recommendation = "Unable to analyze. No valid parameters were extracted from the report. Please upload a clear and valid medical report."
        elif str(prediction).lower() == "needs attention":
            general_recommendation = "Seek medical attention immediately."
        elif str(prediction).lower() == "mostly normal":
            general_recommendation = "Monitor and maintain healthy lifestyle. Consult doctor if symptoms persist."

        return {
            "prediction": str(prediction),
            "confidence": confidence,  # already percentage
            "risk_color": risk_color,
            "risk_level": risk_level,
            "field_tips": field_tips,
            "general_recommendation": general_recommendation,
            "group_predictions": group_predictions,
        }

    except Exception as e:
        print("❌ Prediction Error:", e)
        return {
            "prediction": "Prediction Error",
            "confidence": 0,
            "risk_color": "gray",
            "risk_level": "Unknown",
            "field_tips": {},
            "general_recommendation": "",
        }
