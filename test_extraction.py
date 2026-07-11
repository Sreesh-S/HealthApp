import os
import sys
import django

# Add the project directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'healthapp.settings')
django.setup()

from reports.views import extract_text_from_file

# Test with the PDF file
pdf_path = 'media/reports/blood_report_abnormal.pdf'  # Assuming the file is there

if os.path.exists(pdf_path):
    text = extract_text_from_file(pdf_path, password='9081')
    print("Extracted text:")
    print(text)
    print("\n" + "="*50 + "\n")

    # Test regex patterns
    import re

    # Common patterns for blood test values
    patterns = [
        r'(\w+)\s*:\s*([\d.]+)\s*(\w+)',
        r'(\w+)\s*([\d.]+)\s*(\w+)',
        r'(\w+)\s*-\s*([\d.]+)\s*(\w+)',
        r'(\w+)\s*([\d.]+)\s*(\w+)',
    ]

    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            print(f"Pattern: {pattern}")
            print("Matches:", matches[:10])  # First 10 matches
            print()

else:
    print(f"File not found: {pdf_path}")
