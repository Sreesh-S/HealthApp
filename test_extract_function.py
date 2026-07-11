import os
import sys
import django

# Add the project directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'healthapp.settings')
django.setup()

from reports.views import extract_blood_values

# Test text from the PDF
test_text = """SUNRISE DIAGNOSTICS LABORATORY
12 Health Street, Kottayam, Kerala ¦ Phone: +91 12345 67890 ¦ Email: info@sunrisedx.example
Complete Blood Count & Biochemistry Report
Patient Name:
John Doe
Age/Sex:
45/M
Patient ID:
PT-984521
Date:
2025-09-28
Parameter
Result
Units
Reference Range
Hemoglobin
8.3
g/dL
13.5 - 17.5
RBC
3.9
10^6/μL
4.5 - 5.9
WBC Count
12.5
10^3/μL
4.0 - 11.0
Platelet Count
96.0
10^3/μL
150 - 450
Hematocrit
33.1
%
41 - 53
MCV
105.7
fL
80 - 100
MCH
21.3
pg
27 - 33
MCHC
29.2
g/dL
32 - 36
RDW
15.1
%
11.5 - 14.5
Neutrophils
79.5
%
40 - 70
Lymphocytes
12.2
%
20 - 45
Monocytes
11.3
%
2 - 8
Eosinophils
9.2
%
1 - 6
Basophils
1.2
%
0 - 1
Blood Sugar (Fasting)
165.8
mg/dL
70 - 100
Cholesterol (Total)
228.4
mg/dL
< 200
Creatinine
2.1
mg/dL
0.6 - 1.3
Uric Acid
9.8
mg/dL
2.5 - 7.0
Urea (BUN)
37.5
mg/dL
7 - 20
Bilirubin Total
2.9
mg/dL
0.1 - 1.2
Bilirubin Direct
0.8
mg/dL
0.0 - 0.3
Bilirubin Indirect
1.5
mg/dL
0.1 - 0.9
SGPT (ALT)
229.4
U/L
7 - 56
SGOT (AST)
187.0
U/L
10 - 40
ALP
243.4
U/L
44 - 147
ESR
36.7
mm/hr
0 - 20
CRP
17.4
mg/L
< 5
 This report shows multiple abnormal values. Please consult a physician for further evaluation and
treatment."""

extracted = extract_blood_values(test_text)
print("Extracted values:")
for key, value in extracted.items():
    if value is not None:
        print(f"{key}: {value}")
