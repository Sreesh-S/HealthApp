import os
import sys
import django
import re

# Add the project directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'healthapp.settings')
django.setup()

# Copy the extract_blood_values function here with debug prints
def extract_blood_values_debug(text):
    """
    Regex-based extraction using parameter mapping; returns a dict with value, unit, reference or None.
    Enhanced with multiple patterns to handle various report formats.
    """
    values = {}
    if not text:
        return values

    alternates = {
        "Hemoglobin": ["HEMOGLOBIN BY CYANMETHAEMOGLOBIN", "Hemoglobin", "Haemoglobin", "Hb", "HGB", "HB", "HEMOGLOBIN"],
        "RBC": ["RED BLOOD CELL COUNT", "RBC COUNT", "RBC"],
        "WBC Count": ["WHITE BLOOD CELL COUNT", "TOTAL LEUCOCYTE COUNT", "WBC", "WBC Count"],
        "Platelet Count": ["PLATELET", "PLATELET COUNT", "Platelet Count"],
        "Hematocrit": ["PCV", "PACKED CELL VOLUME", "Hematocrit", "HCT"],
        "MCV": ["MEAN CORPUSCULAR VOLUME", "MCV"],
        "MCH": ["MEAN CORPUSCULAR HEMOGLOBIN", "MCH"],
        "MCHC": ["MEAN CORPUSCULAR HEMOGLOBIN CONCENTRATION", "MCHC"],
        "RDW": ["RED CELL DISTRIBUTION WIDTH", "RDW"],
        "Neutrophils": ["NEUTROPHIL", "NEUTROPHILS", "Neutrophils"],
        "Lymphocytes": ["LYMPHOCYTE", "LYMPHOCYTES", "Lymphocytes"],
        "Monocytes": ["MONOCYTE", "MONOCYTES", "Monocytes"],
        "Eosinophils": ["EOSINOPHIL", "EOSINOPHILS", "Eosinophils"],
        "Basophils": ["BASOPHIL", "BASOPHILS", "Basophils"],
        "Blood Sugar": ["FBS", "FASTING BLOOD SUGAR", "FBS (FASTING BLOOD SUGAR)", "GLUCOSE FASTING", "BLOOD GLUCOSE", "Blood Sugar", "Glucose", "Blood Sugar (Fasting)", "GLUCOSE FASTING,FLUORIDE PLASMA"],
        "Cholesterol": ["CHOLESTEROL TOTAL", "LDL", "HDL", "CHOLESTEROL - LDL", "Cholesterol", "Cholesterol (Total)", "CHOLESTEROL LDL"],
        "Creatinine": ["SERUM CREATININE", "Creatinine"],
        "Uric Acid": ["URIC ACID", "SERUM URIC ACID", "Uric Acid"],
        "Urea": ["BLOOD UREA", "UREA (BLOOD)", "UREA NITROGEN", "Urea", "Urea (BUN)"],
        "Bilirubin Total": ["BILIRUBIN TOTAL", "TOTAL BILIRUBIN", "Bilirubin Total"],
        "Bilirubin Direct": ["BILIRUBIN DIRECT", "DIRECT BILIRUBIN", "Bilirubin Direct"],
        "Bilirubin Indirect": ["INDIRECT BILIRUBIN", "Bilirubin Indirect"],
        "SGPT (ALT)": ["ALANINE AMINOTRANSFERASE", "ALANINE AMINOTRANSFERASE (ALT/SGPT)", "ALT", "SGPT", "SGPT (ALT)", "ALANINE AMINOTRANSFERASE (ALT/SGPT), SERUM"],
        "SGOT (AST)": ["ASPARTATE AMINOTRANSFERASE", "AST", "SGOT", "SGOT (AST)"],
        "ALP": ["ALKALINE PHOSPHATASE", "ALP"],
        "TSH": ["THYROID STIMULATING HORMONE", "TSH"],
        "ESR": ["ERYTHROCYTE SEDIMENTATION RATE", "ESR"],
        "CRP": ["C-REACTIVE ", "CRP"],
    }

    for key, alts in alternates.items():
        print(f"\n--- Checking {key} ---")
        # Pattern 1: Inline format - parameter followed by value (original)
        pattern1 = r"(?:" + "|".join(re.escape(alt) for alt in alts) + r")\s*[:\-]?\s*([\d.,]+)(?:\s+([\d.,]+\s*-\s*[\d.,]+))?"
        print(f"Pattern1: {pattern1}")
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            print(f"Pattern1 match: {match.groups()}")
            value = match.group(1).replace(',', '').strip()
            if value and any(c.isdigit() for c in value):
                try:
                    reference = match.group(2) if match.lastindex > 1 and match.group(2) else None
                    values[key] = {"value": float(value), "reference": reference}
                    print(f"Extracted {key}: {values[key]}")
                    continue
                except ValueError:
                    pass
        else:
            print("Pattern1 no match")

        # Pattern 2: Value followed by parameter
        pattern2 = r"([\d.,]+)\s*(?:g/dL|gm/dL|g/dl|mg/dL|mg/dl|U/L|IU/L|mm/hr|mm/Hr|mg/L|mg/l|10\^6/μL|10\^3/μL|fL|fl|pg|%|μL|ul|µIU/mL)\s*(?:" + "|".join(re.escape(alt) for alt in alts) + r")"
        print(f"Pattern2: {pattern2}")
        match = re.search(pattern2, text, re.IGNORECASE)
        if match:
            print(f"Pattern2 match: {match.groups()}")
            value = match.group(1).replace(',', '').strip()
            if value and any(c.isdigit() for c in value):
                try:
                    values[key] = {"value": float(value), "reference": None}
                    print(f"Extracted {key}: {values[key]}")
                    continue
                except ValueError:
                    pass
        else:
            print("Pattern2 no match")

        # Pattern 4: Parameter value (no separator)
        pattern4 = r"(?:" + "|".join(re.escape(alt) for alt in alts) + r")\s*([\d.,]+)"
        print(f"Pattern4: {pattern4}")
        match = re.search(pattern4, text, re.IGNORECASE)
        if match:
            print(f"Pattern4 match: {match.groups()}")
            value = match.group(1).replace(',', '').strip()
            if value and any(c.isdigit() for c in value):
                try:
                    values[key] = {"value": float(value), "reference": None}
                    print(f"Extracted {key}: {values[key]}")
                    continue
                except ValueError:
                    pass
        else:
            print("Pattern4 no match")

        # Pattern 5: Value parameter (no unit)
        pattern5 = r"([\d.,]+)\s*(?:" + "|".join(re.escape(alt) for alt in alts) + r")"
        print(f"Pattern5: {pattern5}")
        match = re.search(pattern5, text, re.IGNORECASE)
        if match:
            print(f"Pattern5 match: {match.groups()}")
            value = match.group(1).replace(',', '').strip()
            if value and any(c.isdigit() for c in value):
                try:
                    values[key] = {"value": float(value), "reference": None}
                    print(f"Extracted {key}: {values[key]}")
                    continue
                except ValueError:
                    pass
        else:
            print("Pattern5 no match")

        # Pattern 3: Table format - parameter in one line, value in next
        pattern3 = r"(?:" + "|".join(re.escape(alt) for alt in alts) + r").*\s*$"
        print(f"Pattern3: {pattern3}")
        lines = text.split('\n')
        for i, line in enumerate(lines):
            if re.search(pattern3, line, re.IGNORECASE):
                print(f"Pattern3 found at line {i}: {repr(line)}")
                # Look for value in next few lines
                for j in range(1, min(4, len(lines) - i)):
                    next_line = lines[i + j].strip()
                    print(f"Checking next line {i+j}: {repr(next_line)}")
                    value_match = re.search(r"([\d.,]+)", next_line)
                    if value_match:
                        value = value_match.group(1).replace(',', '').strip()
                        if value and any(c.isdigit() for c in value):
                            try:
                                values[key] = {"value": float(value), "reference": None}
                                print(f"Extracted {key}: {values[key]}")
                                break
                            except ValueError:
                                pass
                    else:
                        print("No value match in next line")
                break
        else:
            print("Pattern3 no match")

    return values

# Test with the text
test_text = """DIAGNOSTIC REPORT

PATIENT NAME :  SREELAKSHMI
PATIENT ID       : SREEF0410984020
ACCESSION NO : 4020YC002628
AGE/SEX    :26 Years
Female
ABHA NO          :
DRAWN      :14/03/2025 08:01:46
RECEIVED  :14/03/2025 08:03:44
REPORTED  :14/03/2025 09:59:14
REF. DOCTOR : DR. AMAL DEV MD(MED) DRNB (ENDO)
CLIENT PATIENT ID:
SREELAKSHMI
Final
Results
Biological Reference Interval
Test Report Status
Units
HAEMATOLOGY
HEMOGLOBIN BY CYANMETHAEMOGLOBIN
HEMOGLOBIN
13.1
12.0 - 15.0
gm/dL
Interpretation(s)
HEMOGLOBIN BY CYANMETHAEMOGLOBIN-Hemoglobin estimation by cyanmethaemoglobin technique is a standard method and is used to diagnose the presence of anemia
or polycythemia in the person tested.
View Details
View Report
Page 1 Of 3
BEENAMOL K S
LAB TECHNOLOGIST
ULR No.666000012801520-4020
DDRC AGILUS PATHLABS LIMITED
DDRC SRL, Paikattu Building, Central Junction, Changanachery,Kottayam - 686 105.
Kottayam
KERALA, INDIA
Tel : 93334 93334
Email : customercare.ddrc@agilus.in
PERFORMED AT :

DIAGNOSTIC REPORT

PATIENT NAME :  SREELAKSHMI
PATIENT ID       : SREEF0410984020
ACCESSION NO : 4020YC002628
AGE/SEX    :26 Years
Female
ABHA NO          :
DRAWN      :14/03/2025 08:01:46
RECEIVED  :14/03/2025 08:03:44
REPORTED  :14/03/2025 09:59:14
REF. DOCTOR : DR. AMAL DEV MD(MED) DRNB (ENDO)
CLIENT PATIENT ID:
SREELAKSHMI
Final
Results
Biological Reference Interval
Test Report Status
Units
BIOCHEMISTRY
GLUCOSE FASTING,FLUORIDE PLASMA
FBS (FASTING BLOOD SUGAR)
96
Diabetes Mellitus : > or = 126.
Impaired fasting Glucose/
Prediabetes : 101 - 125.
Hypoglycemia     : < 55.
mg/dL
ALANINE AMINOTRANSFERASE (ALT/SGPT), SERUM
ALANINE AMINOTRANSFERASE (ALT/SGPT)
10
Adults : < 35
U/L
Interpretation(s)
GLUCOSE FASTING,FLUORIDE PLASMA-TEST DESCRIPTION
Normally, the glucose concentration in extracellular fluid is closely regulated so that a source of energy is readily available to tissues and sothat no glucose is excreted in the
urine.
Increased in:Diabetes mellitus, Cushing’ s syndrome (10 – 15%), chronic pancreatitis (30%). Drugs:corticosteroids,phenytoin, estrogen, thiazides.
Decreased in :Pancreatic islet cell disease with increased insulin,insulinoma,adrenocortical insufficiency,hypopituitarism,diffuse liver disease,
malignancy(adrenocortical,stomach,fibrosarcoma),infant of a diabetic mother,enzyme deficiency diseases(e.g.galactosemia),Drugs-insulin,ethanol,propranolol
sulfonylureas,tolbutamide,and other oral hypoglycemic agents.
NOTE: While random serum glucose levels correlate with home glucose monitoring results (weekly mean capillary glucose values),there is wide fluctuation within
individuals.Thus, glycosylated hemoglobin(HbA1c) levels are favored to monitor glycemic control.
High fasting glucose level in comparison to post prandial glucose level may be seen due to effect of Oral Hypoglycaemics & Insulin treatment,Renal Glyosuria,Glycaemic
index & response to food consumed,Alimentary Hypoglycemia,Increased insulin response & sensitivity etc.
ALANINE AMINOTRANSFERASE (ALT/SGPT), SERUM-ALT test measures the amount of this enzyme in the blood.ALT is found mainly in the liver, but also in smaller amounts
in the kidneys,heart,muscles and pancreas.It is commonly measured  as a part of a diagnostic evaluation of hepatocellular injury to determine liver health.AST levels
increase during acute hepatitis, sometimes due to a viral infection, ischemia to the liver, chronic hepatitis,obstruction of bile ducts,cirrhosis.
View Details
View Report
Page 2 Of 3
TINSON V J
LAB SUPERVISIOR
ULR No.666000012801520-4020
DDRC AGILUS PATHLABS LIMITED
DDRC SRL, Paikattu Building, Central Junction, Changanachery,Kottayam - 686 105.
Kottayam
KERALA, INDIA
Tel : 93334 93334
Email : customercare.ddrc@agilus.in
PERFORMED AT :

DIAGNOSTIC REPORT

PATIENT NAME :  SREELAKSHMI
PATIENT ID       : SREEF0410984020
ACCESSION NO : 4020YC002628
AGE/SEX    :26 Years
Female
ABHA NO          :
DRAWN      :14/03/2025 08:01:46
RECEIVED  :14/03/2025 08:03:44
REPORTED  :14/03/2025 09:59:14
REF. DOCTOR : DR. AMAL DEV MD(MED) DRNB (ENDO)
CLIENT PATIENT ID:
SREELAKSHMI
Final
Results
Biological Reference Interval
Test Report Status
Units
SPECIALISED CHEMISTRY - HORMONE
TSH
TSH
1.570
18-49yrs(Non Pregnant) : 0.4-
4.2
Pregnant(Trimester wise)
1st : 0.1-2.5
2nd : 0.2-3
3rd : 0.3-3
µIU/mL
Interpretation(s)
TSH-Below mentioned are the guidelines for Pregnancy related reference ranges for TSH.
---------------------------------------------------------------------------------------------------------
Levels in                        TSH
Pregnancy                     (µIU/mL)
First Trimester               0.1 - 2.5
.
2nd Trimester                0.2 – 3.0
.
3rd Trimester                0.3 – 3.0
-------------------------------------------------------------------------------------------------------
NOTE: TSH concentrations in apparently normal euthyroid subjects are known to be highly skewed, with a strong tailed distribution towards higher TSH values. This is well
documented in the pediatric population including the infant age group.
**End Of Report**
Please visit www.agilusdiagnostics.com for related Test Information for this accession
View Details
View Report
Page 3 Of 3
TINSON V J
LAB SUPERVISIOR
ULR No.666000012801520-4020
DDRC AGILUS PATHLABS LIMITED
DDRC SRL, Paikattu Building, Central Junction, Changanachery,Kottayam - 686 105.
Kottayam
KERALA, INDIA
Tel : 93334 93334
Email : customercare.ddrc@agilus.in
PERFORMED AT :

DIAGNOSTIC REPORT

PATIENT NAME :  SREELAKSHMI
PATIENT ID       : SREEF0410984020
ACCESSION NO : 4020YC002628
AGE/SEX    :26 Years
Female
ABHA NO          :
DRAWN      :14/03/2025 08:01:46
RECEIVED  :14/03/2025 08:03:44
REPORTED  :14/03/2025 12:36:58
REF. DOCTOR : DR. AMAL DEV MD(MED) DRNB (ENDO)
CLIENT PATIENT ID:
SREELAKSHMI
Final
Results
Test Report Status
Units
BIOCHEMISTRY
CHOLESTEROL - LDL, SERUM
CHOLESTEROL LDL
109
Desirable  : < 110
Borderline : 110-129
High         : >or = 130
mg/dL
**End Of Report**
Please visit www.agilusdiagnostics.com for related Test Information for this accession
View Details
View Report
Page 1 Of 1
PRASEEDA S NAIR
BIOCHEMIST
ULR No.666000012801520-4025
DDRC AGILUS PATHLABS LIMITED
CSI Complex,Baker Junction,
Kottayam, 686001
KERALA, INDIA
Tel : 93334 93334
Email : customercare.ddrc@agilus.in
PERFORMED AT :
"""

extracted = extract_blood_values_debug(test_text)
print("\nFinal extracted values:")
for key, value in extracted.items():
    print(f"{key}: {value}")
