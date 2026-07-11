# Smart Blood Report Analyzer 🩸💻

A Django-based smart medical assistant that extracts blood test report parameters from uploaded PDFs or images using OCR (Optical Character Recognition) and analyzes them using a Machine Learning model to evaluate overall health, assess group-wise risk levels, and provide clinical recommendations.

---

## 🌟 Key Features

1. **User Authentication & Profiles**: Secure registration, login, and profile creation (supporting gender-specific reference ranges).
2. **Layout-Aware OCR Extraction**:
   - Parses text directly from digital PDFs using **PyMuPDF**.
   - Falls back to **PyTesseract** image-to-data OCR for scanned reports or image uploads, preserving structure.
   - Robust key-value matching with an advanced lookahead engine to handle multiple test formats.
3. **Machine Learning Classifier**:
   - Assesses health metrics across 5 critical groups: **Blood (CBC)**, **Liver (LFT)**, **Kidney (KFT)**, **Sugar/Metabolic**, and **Inflammatory**.
   - Categorizes reports as **Normal**, **Mostly Normal**, or **Needs Attention** with corresponding risk levels (Low, Medium, High).
4. **Actionable Clinical Tips**: Generates targeted advice and tips for Low or High parameters.
5. **Interactive Dashboard & History**:
   - Displays a comprehensive dashboard showing medical history.
   - Visualizes health trend charts over time.
6. **Admin Analytics Panel**: Interactive dashboard for staff to view metrics, system users, and aggregate diagnostics.

---

## 🛠️ Technology Stack

- **Backend**: Python, Django
- **Database**: SQLite (Development)
- **OCR Engine**: PyMuPDF (fitz), Tesseract OCR (pytesseract)
- **ML / Data Processing**: joblib, numpy, scikit-learn
- **Frontend**: Vanilla CSS, HTML5, JavaScript (responsive design, dynamic charts)
- **Production Server**: Gunicorn

---

## 🚀 Quick Start / Local Installation

### Prerequisites
- Python 3.10+
- [Tesseract OCR engine](https://github.com/UB-Mannheim/tesseract/wiki) installed on your system (and added to system PATH).

### Steps
1. **Clone the repository**:
   ```bash
   git clone https://github.com/Sreesh-S/Smart-blood-report-analyzer.git
   cd Smart-blood-report-analyzer
   ```

2. **Set up a Virtual Environment**:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run Database Migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Run the Development Server**:
   ```bash
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/` in your browser.

---

## 🌐 Production Hosting

### Hosting on Render (Automated Deployments)

1. Sign up on [Render.com](https://render.com/).
2. Create a new **Web Service** and connect it to your GitHub repository.
3. Set the following configurations:
   - **Environment**: `Python`
   - **Build Command**:
     ```bash
     pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
     ```
   - **Start Command**:
     ```bash
     gunicorn healthapp.wsgi:application
     ```
4. Render will deploy it automatically and host it live.
