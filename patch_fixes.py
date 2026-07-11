import codecs
import re
import os

BASE_DIR = r"c:\Users\ssree\OneDrive\Desktop\S SREESH\healthapp\healthapp\reports"

# 1. Update models.py
models_path = os.path.join(BASE_DIR, "models.py")
with codecs.open(models_path, "r", "utf-8") as f:
    models_content = f.read()

if "sodium = models.FloatField" not in models_content:
    models_content = models_content.replace(
        "blood_sugar = models.FloatField(null=True, blank=True)",
        "blood_sugar = models.FloatField(null=True, blank=True)\n    sodium = models.FloatField(null=True, blank=True)\n    potassium = models.FloatField(null=True, blank=True)"
    )
    with codecs.open(models_path, "w", "utf-8") as f:
        f.write(models_content)
    print("models.py updated.")

# 2. Update ml_utils.py
ml_utils_path = os.path.join(BASE_DIR, "ml_utils.py")
with codecs.open(ml_utils_path, "r", "utf-8") as f:
    ml_content = f.read()

# Fix ranges across all blocks
ml_content = ml_content.replace('"WBC": (4.5, 11)', '"WBC": (4000, 11000)')
ml_content = ml_content.replace('"WBC": (4, 11)', '"WBC": (4000, 11000)')
ml_content = ml_content.replace('"Platelets": (150, 450)', '"Platelets": (150000, 450000)')
ml_content = ml_content.replace('"Urea": (7, 20)', '"Urea": (18, 55)')

# Add Na/K to normal_ranges globally at the top
if '"Sodium": (135, 145)' not in ml_content:
    ml_content = ml_content.replace(
        '"Blood_Sugar": (70, 140),',
        '"Blood_Sugar": (70, 140),\n    "Sodium": (135, 145),\n    "Potassium": (3.5, 5.1),'
    )
    # Add to all gender blocks
    ml_content = ml_content.replace(
        '"Blood_Sugar": (70, 100),',
        '"Blood_Sugar": (70, 100),\n                "Sodium": (135, 145),\n                "Potassium": (3.5, 5.1),'
    )
    # Add to defaults blocks
    ml_content = ml_content.replace(
        '"Blood_Sugar": 85,',
        '"Blood_Sugar": 85,\n                "Sodium": 140,\n                "Potassium": 4.0,'
    )

ml_content = ml_content.replace(
"""            if abnormal_count == 0:
                pred = "Normal"
            elif abnormal_count == 1 and total_available == 1:
                # Single abnormal field in group with only one field
                pred = "Mild Abnormal"
            elif abnormal_count <= 2:
                pred = "Mild Abnormal"
            else:
                pred = "Abnormal\"\"\"""",
"""            if abnormal_count == 0:
                pred = "Normal"
            elif abnormal_count <= total_available * 0.4:
                pred = "Mild Abnormal"
            else:
                pred = "Abnormal\"\"\""""
)

# Replace the exact block in ml_utils.py (note: it's not a multiline replace with Regex here because whitespace is tricky)
import re
ml_content = re.sub(
r'            if abnormal_count == 0:\s+pred = "Normal"\s+elif abnormal_count == 1 and total_available == 1:\s+# Single abnormal field in group with only one field\s+pred = "Mild Abnormal"\s+elif abnormal_count <= 2:\s+pred = "Mild Abnormal"\s+else:\s+pred = "Abnormal"',
r"""            if abnormal_count == 0:
                pred = "Normal"
            elif abnormal_count <= total_available * 0.4:
                pred = "Mild Abnormal"
            else:
                pred = "Abnormal\"""", ml_content
)


ml_content = re.sub(
r'        # General recommendation if prediction is abnormal\s+general_recommendation = ""\s+if str\(prediction\)\.lower\(\) == "insufficient data":.*?Please consult a healthcare professional for further evaluation\."',
r"""        # General recommendation if prediction is abnormal
        general_recommendation = ""
        if confidence < 60 and str(prediction).lower() != "insufficient data":
            general_recommendation = "Some data may be missing or uncertain. Results should be interpreted cautiously."
        elif str(prediction).lower() == "insufficient data":
            general_recommendation = "Unable to analyze. No valid parameters were extracted from the report. Please upload a clear and valid medical report."
        elif str(prediction).lower() != "normal":
            general_recommendation = "The prediction indicates an abnormal condition. Please consult a healthcare professional for further evaluation.\"""",
ml_content, flags=re.DOTALL
)

with codecs.open(ml_utils_path, "w", "utf-8") as f:
    f.write(ml_content)
print("ml_utils.py updated.")

# 3. Update views.py
views_path = os.path.join(BASE_DIR, "views.py")
with codecs.open(views_path, "r", "utf-8") as f:
    views_content = f.read()

# Update exact reference ranges strings
views_content = views_content.replace('"WBC Count": (4, 11)', '"WBC Count": (4000, 11000)')
views_content = views_content.replace('"Platelet Count": (150, 450)', '"Platelet Count": (150000, 450000)')
views_content = views_content.replace('"Urea": (7, 20)', '"Urea": (18, 55)')

views_content = views_content.replace('"wbc": [4000, 11000]', '"wbc": [4000, 11000]')
views_content = views_content.replace('"platelets": [150000, 450000]', '"platelets": [150000, 450000]')
views_content = views_content.replace('"urea": [10, 50]', '"urea": [18, 55]')

# numeric_fields injection for report_history
views_content = views_content.replace(
    "'blood_sugar','cholesterol','creatinine','uric_acid','urea','bilirubin_total',",
    "'blood_sugar','cholesterol','creatinine','uric_acid','urea','sodium','potassium','bilirubin_total',"
)

# units injection
views_content = views_content.replace(
    "'blood_sugar': 'mg/dL', 'cholesterol': 'mg/dL', 'creatinine': 'mg/dL',",
    "'blood_sugar': 'mg/dL', 'cholesterol': 'mg/dL', 'creatinine': 'mg/dL',\n        'sodium': 'mEq/L', 'potassium': 'mEq/L',"
)
views_content = views_content.replace(
    "'uric_acid': 'heartbeat', 'urea': 'heartbeat', 'bilirubin_total': 'heartbeat',",
    "'uric_acid': 'heartbeat', 'urea': 'heartbeat', 'sodium': 'flask', 'potassium': 'flask', 'bilirubin_total': 'heartbeat',"
)

# Extract mappings
views_content = views_content.replace(
    '"Blood Sugar": report.blood_sugar,',
    '"Blood Sugar": report.blood_sugar,\n        "Sodium": report.sodium if hasattr(report, "sodium") else None,\n        "Potassium": report.potassium if hasattr(report, "potassium") else None,'
)

views_content = views_content.replace(
    '"Blood Sugar": "mg/dL",',
    '"Blood Sugar": "mg/dL",\n        "Sodium": "mEq/L",\n        "Potassium": "mEq/L",'
)

views_content = views_content.replace(
    '"Blood Sugar": "blood_sugar",',
    '"Blood Sugar": "blood_sugar",\n                "Sodium": "sodium",\n                "Potassium": "potassium",'
)


# Replace extract_blood_values completely with new robust lookahead and comma strip
start_idx = views_content.find("def extract_blood_values(text):")
end_idx = views_content.find("# ========= ADMIN VIEWS =========", start_idx)

new_func = """def extract_blood_values(text):
    \"\"\"
    Advanced robust line-by-line extraction.
    Returns: a dict mapping parameter keys to {"value": float, "unit": None, "reference": None} or None.
    \"\"\"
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

    values = {k: None for k in alternates.keys()}
    if not text:
        return values

    all_alts = []
    for k, v_list in alternates.items():
        for v in v_list:
            all_alts.append((v, k))
    
    # match longest names first 
    all_alts.sort(key=lambda x: len(x[0]), reverse=True)

    lines = text.split("\\n")
    for i, line in enumerate(lines):
        line_upper = line.upper()
        best_key = None
        matched_phrase = None
        for alt_upper, key in all_alts:
            if re.search(r'\\b' + re.escape(alt_upper) + r'\\b', line_upper) or (len(alt_upper)>3 and alt_upper in line_upper):
                best_key = key
                matched_phrase = alt_upper
                break
        
        if best_key and values[best_key] is None:
            # remove the matched parameter to isolate the numbers
            rem_line = re.sub(re.escape(matched_phrase), "", line_upper, count=1, flags=re.IGNORECASE)
            # Find possible numeric values, replacing commas for formats like "4,800"
            numbers = re.findall(r"\\b(?:\\d+\\.\\d+|\\d+)\\b", rem_line.replace(",", ""))
            
            # Lookahead securely 
            if not numbers:
                lookahead = ""
                # line i+1
                if i + 1 < len(lines):
                    next_line = lines[i+1].upper()
                    has_other_param = False
                    for alt_u, check_key in all_alts:
                        if check_key != best_key and (re.search(r'\\b' + re.escape(alt_u) + r'\\b', next_line) or (len(alt_u)>3 and alt_u in next_line)):
                            has_other_param = True
                            break
                    if not has_other_param:
                        lookahead += " " + lines[i+1]
                        # line i+2
                        if i + 2 < len(lines):
                            next2_line = lines[i+2].upper()
                            has_other_param2 = False
                            for alt_u, check_key in all_alts:
                                if check_key != best_key and (re.search(r'\\b' + re.escape(alt_u) + r'\\b', next2_line) or (len(alt_u)>3 and alt_u in next2_line)):
                                    has_other_param2 = True
                                    break
                            if not has_other_param2:
                                lookahead += " " + lines[i+2]
                
                numbers = re.findall(r"\\b(?:\\d+\\.\\d+|\\d+)\\b", lookahead.replace(",", ""))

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
"""
views_content = views_content[:start_idx] + new_func + "\n\n" + views_content[end_idx:]

with codecs.open(views_path, "w", "utf-8") as f:
    f.write(views_content)
    
print("views.py updated.")

