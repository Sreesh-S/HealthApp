import codecs
import re

file_path = r"c:\Users\ssree\OneDrive\Desktop\S SREESH\healthapp\healthapp\reports\views.py"

with codecs.open(file_path, "r", "utf-8") as f:
    content = f.read()

start_idx = content.find("def extract_text_from_file(filepath, password=None):")
end_idx = content.find("# ========= ADMIN VIEWS =========", start_idx)

new_code = """def extract_text_from_file(filepath, password=None):
    \"\"\"
    Extract text from PDFs (handles locked/encrypted files) or images with layout preservation.
    Returns: (text, error_message)
    \"\"\"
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
                    
                    page_text = "\\n".join(lines)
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
                    text_parts.append("\\n".join(lines_ocr))

            full_text = "\\n".join(text_parts)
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
                 
            text = "\\n".join(lines)
            if not text.strip():
                return None, "No text could be extracted from this image."
            return text, None

    except Exception as e:
        logger.exception(f"Error extracting text from {filepath}: {e}")
        return None, f"Extraction error: {str(e)}"


def extract_blood_values(text):
    \"\"\"
    Advanced robust line-by-line extraction.
    Returns: a dict mapping parameter keys to {"value": float, "unit": None, "reference": None} or None.
    \"\"\"
    alternates = {
        "Hemoglobin": ["HEMOGLOBIN", "HAEMOGLOBIN", "HB", "HGB"],
        "RBC": ["RED BLOOD CELL COUNT", "RBC COUNT", "RBC"],
        "WBC Count": ["WHITE BLOOD CELL COUNT", "TOTAL LEUCOCYTE COUNT", "TLC", "WBC COUNT", "WBC"],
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
        "Urea": (2, 200), "Bilirubin Total": (0, 30), "Bilirubin Direct": (0, 20),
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
    # match longest names first to prevent "WBC" capturing "WBC COUNT"
    all_alts.sort(key=lambda x: len(x[0]), reverse=True)

    lines = text.split("\\n")
    for line in lines:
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
            # Find possible numeric values
            numbers = re.findall(r"\\b(?:\\d+\\.\\d+|\\d+)\\b", rem_line)
            
            for num_str in numbers:
                try:
                    val = float(num_str)
                    min_val, max_val = valid_ranges.get(best_key, (0, 1000000))
                    
                    # Fix units internally
                    if best_key == "WBC Count" and 0 < val < 50:
                        val *= 1000  # sometimes they write 4.5 for 4500
                    elif best_key == "Platelet Count" and 0 < val < 1000:
                        val *= 1000
                        if val < 1000: val *= 100  # "1.5" lakhs
                        
                    if min_val <= val <= max_val:
                        values[best_key] = {"value": val, "unit": None, "reference": None}
                        break
                except ValueError:
                    continue

    return values
"""

content = content[:start_idx] + new_code + "\n\n" + content[end_idx:]

with codecs.open(file_path, "w", "utf-8") as f:
    f.write(content)

print("Patch applied to views.py successfully")
