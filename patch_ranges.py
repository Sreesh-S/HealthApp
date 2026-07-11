import codecs
import re
import os

BASE_DIR = r"c:\Users\ssree\OneDrive\Desktop\S SREESH\healthapp\healthapp\reports"

# 1. UPDATE VIEWS.PY REFERENCE RANGES
views_path = os.path.join(BASE_DIR, "views.py")
with codecs.open(views_path, "r", "utf-8") as f:
    views_content = f.read()

# Update specific ranges
views_content = views_content.replace('"Neutrophils": (40, 60)', '"Neutrophils": (40, 80)')
views_content = views_content.replace('"Neutrophils": (40, 70)', '"Neutrophils": (40, 80)')
views_content = views_content.replace('"Blood Sugar": (70, 100)', '"Blood Sugar": (70, 140)')

if '"Sodium": (135, 148)' not in views_content:
    views_content = views_content.replace(
        '"Blood Sugar": (70, 140),',
        '"Blood Sugar": (70, 140),\n    "Sodium": (135, 148),\n    "Potassium": (3.5, 5.3),'
    )
    views_content = views_content.replace(
        '"blood_sugar": [70, 140],  # mg/dL (fasting)',
        '"blood_sugar": [70, 140],  # mg/dL (fasting)\n        "sodium": [135, 148],\n        "potassium": [3.5, 5.3],'
    )

# Update overall recommendation logic (around line 465)
old_rec_logic = """    abnormal_count = sum(1 for f in field_data if f["status"] in ["Low", "High"])
    missing_count = sum(1 for f in field_data if f["value"] == "--")
    if abnormal_count == 0:
        overall_recommendation = "Your report shows normal values. Continue maintaining a healthy lifestyle."
    elif abnormal_count <= 2:
        overall_recommendation = "Mild abnormalities detected. Schedule a follow-up with your doctor for further evaluation."
    elif abnormal_count <= 5:
        overall_recommendation = "Moderate abnormalities detected. Consult your doctor soon for comprehensive check-up."
    else:
        overall_recommendation = "Severe abnormalities detected. Seek immediate medical attention."
    if missing_count > 0:
        overall_recommendation = f"Some data could not be extracted. {overall_recommendation}"
"""
new_rec_logic = """    abnormal_count = sum(1 for f in field_data if f["status"] in ["Low", "High"])
    missing_count = sum(1 for f in field_data if f["value"] == "--")
    pred_str = str(ml_result.get("prediction", "")).lower()
    conf_val = ml_result.get("confidence", 100)
    
    if conf_val < 60:
        overall_recommendation = "Results may be incomplete. Interpret cautiously."
    elif abnormal_count == 0:
        overall_recommendation = "Your report shows normal values. Continue maintaining a healthy lifestyle."
    elif pred_str == "mostly normal" or abnormal_count <= 2:
        overall_recommendation = "Monitor and maintain healthy lifestyle."
    elif pred_str == "needs attention" and abnormal_count > 3:
        overall_recommendation = "Seek medical attention immediately."
    else:
        overall_recommendation = "Consult doctor if symptoms persist."
"""

if "overall_recommendation = \"Results may be incomplete. Interpret cautiously.\"" not in views_content:
    if old_rec_logic in views_content:
        views_content = views_content.replace(old_rec_logic, new_rec_logic)
    else:
        # Fallback regex substitution
        views_content = re.sub(
            r'    abnormal_count = sum\(1 for f in field_data if f\["status"\] in \["Low", "High"\]\).*?overall_recommendation\}"',
            new_rec_logic.strip(),
            views_content,
            flags=re.DOTALL
        )

with codecs.open(views_path, "w", "utf-8") as f:
    f.write(views_content)
print("views.py ranges and tones updated.")

# 2. UPDATE ML_UTILS.PY PREDICTION LOGIC AND RANGES
ml_utils_path = os.path.join(BASE_DIR, "ml_utils.py")
with codecs.open(ml_utils_path, "r", "utf-8") as f:
    ml_content = f.read()

# Fix ranges
ml_content = ml_content.replace('"Neutrophils": (40, 60)', '"Neutrophils": (40, 80)')
ml_content = ml_content.replace('"Neutrophils": (50, 70)', '"Neutrophils": (40, 80)')
ml_content = ml_content.replace('"Blood_Sugar": (70, 100)', '"Blood_Sugar": (70, 140)')
# Ensure sodium/potassium bounds
ml_content = ml_content.replace('"Sodium": (135, 145)', '"Sodium": (135, 148)')
ml_content = ml_content.replace('"Potassium": (3.5, 5.1)', '"Potassium": (3.5, 5.3)')

# Group prediction logic fix
old_group_logic = """            if abnormal_count == 0:
                pred = "Normal"
            elif abnormal_count <= total_available * 0.4:
                pred = "Mild Abnormal"
            else:
                pred = "Abnormal\""""
new_group_logic = """            if abnormal_count == 0:
                pred = "Normal"
            elif abnormal_count <= max(1, total_available * 0.5):
                pred = "Mild Abnormal"
            else:
                pred = "Abnormal\""""

ml_content = ml_content.replace(old_group_logic, new_group_logic)

# Overall prediction logic fix
old_overall_logic = """        else:
            if any(gp["prediction"] == "Abnormal" for gp in group_predictions.values()):
                overall_pred = "Needs Attention"
            elif any(gp["prediction"] == "Mild Abnormal" for gp in group_predictions.values()):
                overall_pred = "Mostly Normal"
            else:
                overall_pred = "Normal\""""

new_overall_logic = """        else:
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
                overall_pred = "Normal\""""

ml_content = re.sub(
    r'        else:\s+if any\(gp\["prediction"\] == "Abnormal" for gp in group_predictions\.values\(\)\):\s+overall_pred = "Needs Attention"\s+elif any\(gp\["prediction"\] == "Mild Abnormal" for gp in group_predictions\.values\(\)\):\s+overall_pred = "Mostly Normal"\s+else:\s+overall_pred = "Normal"',
    new_overall_logic.strip(),
    ml_content
)

# Confidence warning formatting
old_conf_logic = """        if confidence < 60 and str(prediction).lower() != "insufficient data":
            general_recommendation = "Some data may be missing or uncertain. Results should be interpreted cautiously."
        elif str(prediction).lower() == "insufficient data":
            general_recommendation = "Unable to analyze. No valid parameters were extracted from the report. Please upload a clear and valid medical report."
        elif str(prediction).lower() != "normal":
            general_recommendation = "The prediction indicates an abnormal condition. Please consult a healthcare professional for further evaluation.\""""

new_conf_logic = """        if confidence < 60 and str(prediction).lower() != "insufficient data":
            general_recommendation = "Results may be incomplete. Interpret cautiously."
        elif str(prediction).lower() == "insufficient data":
            general_recommendation = "Unable to analyze. No valid parameters were extracted from the report. Please upload a clear and valid medical report."
        elif str(prediction).lower() == "needs attention":
            general_recommendation = "Seek medical attention immediately."
        elif str(prediction).lower() == "mostly normal":
            general_recommendation = "Monitor and maintain healthy lifestyle. Consult doctor if symptoms persist.\""""

ml_content = ml_content.replace(old_conf_logic, new_conf_logic)

with codecs.open(ml_utils_path, "w", "utf-8") as f:
    f.write(ml_content)
print("ml_utils.py ranges and logic updated.")
