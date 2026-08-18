# AI-Based Career Recommendation System Using Machine Learning

A complete, software-oriented academic project designed for B.E. Computer Science and Engineering (AI & ML) students. This platform collects student technical skills, programming proficiency, aptitude scores, project experience, academics, and domain interests to accurately predict and rank top suitable career roles using supervised Machine Learning classification algorithms.

---

## 🌟 Key Features

1. **Supervised Machine Learning Pipeline:** Trained on 1,200 realistic student records comparing 6 classification algorithms (**Logistic Regression, Decision Tree, Random Forest, K-Nearest Neighbors, Support Vector Machine, Gradient Boosting**).
2. **Top 3 Career Recommendations & Suitability Score:** Predicts top 3 suitable career roles with calibrated Career Suitability Scores (%).
3. **Explainable AI (XAI):** Provides match rationale highlighting positive skill drivers and growth areas.
4. **Skill Gap Matrix:** Quantitative comparison of current student ratings against industry benchmarks (1-5 scale).
5. **Personalized Learning Roadmap:** Sequential 6-step curriculum prioritizing identified weak skills.
6. **Project Recommendations:** Curated Beginner, Intermediate, and Advanced project ideas aligned with predicted roles.
7. **Resume Skill Analyzer:** Extracts text from PDF and DOCX resume uploads using `PyMuPDF` and `python-docx`.
8. **Relational Database & Fallback:** Support for MySQL (`career_recommendation_db`) with automatic SQLite fallback (`data/career_app.db`).
9. **Modern Responsive UI:** Glassmorphism UI built with HTML5, CSS3, Bootstrap 5, and Chart.js graphics.
10. **Automated Unit Testing:** Full test suite covering dataset validation, ML training, predictions, and Flask routes.

---

## 📁 Project Architecture

```
d:/ai carrer recomendation/
│
├── app.py                      # Flask Application Server & Controllers
├── config.py                   # Configuration & Environment Handler
├── requirements.txt            # Python Dependencies
├── README.md                   # Full Documentation & Setup Guide
├── .env.example                # Template Environment Variables
├── .gitignore                  # Git Ignore Definitions
│
├── data/
│   ├── career_dataset.csv      # Generated 1,200 Record Synthetic Dataset
│   └── career_app.db           # SQLite Fallback Database (Auto-created)
│
├── models/
│   ├── career_model.pkl        # Trained Best Classifier Model
│   ├── preprocessing.pkl       # Scalers, Label Encoders & Feature Metadata
│   └── evaluation_results.json # Saved Model Evaluation Metrics
│
├── database/
│   └── schema.sql              # MySQL Database Schema Script
│
├── src/
│   ├── __init__.py
│   ├── generate_dataset.py     # Realistic Dataset Generator
│   ├── validate_dataset.py     # Dataset Quality & Constraint Checker
│   ├── train_model.py          # ML Algorithm Training & Model Selection
│   ├── evaluate_model.py       # Classification Metrics Calculation
│   ├── prediction.py           # Career Prediction & Suitability Engine
│   ├── explainability.py       # Explainable AI Match Rationale
│   ├── skill_gap.py            # Skill Benchmark Matrix Analyzer
│   ├── roadmap.py              # Step-by-Step Personalized Learning Roadmap
│   ├── project_recommender.py  # Recommended Projects Catalog
│   ├── resume_analyzer.py      # PDF / DOCX Resume Skill Parser
│   └── db_helper.py            # Database Layer (MySQL + SQLite Fallback)
│
├── templates/
│   ├── base.html               # Master Layout Template
│   ├── index.html              # Home Page
│   ├── about.html              # About Project Page
│   ├── login.html              # Student Login Page
│   ├── register.html           # Student Registration Page
│   ├── profile.html            # Profile Summary Page
│   ├── assessment.html         # Multi-Step Skill Assessment Wizard
│   ├── results.html            # Prediction Results Page
│   ├── skill_gap.html          # Skill Gap Breakdown Table
│   ├── roadmap.html            # Learning Roadmap View
│   ├── projects.html           # Recommended Projects Catalog
│   ├── resume.html             # Resume Upload & Skill Extraction
│   ├── dashboard.html          # Student Dashboard with Chart.js
│   ├── history.html            # Historical Assessments View
│   └── career_info.html        # Detailed 8 Career Roles Catalog
│
├── static/
│   ├── css/
│   │   └── style.css           # Premium Glassmorphism Theme CSS
│   └── js/
│       └── script.js           # Multi-Step Wizard & UI Interactions
│
├── tests/
│   ├── __init__.py
│   ├── test_model.py           # ML Model Unit Tests
│   ├── test_prediction.py      # Recommendation Logic Tests
│   └── test_app.py             # Flask HTTP Route Tests
│
└── docs/
    ├── PROJECT_REPORT.md       # 27-Section Academic Project Report
    ├── PRESENTATION_SLIDES.md  # 20-Slide Presentation Outline & Speaker Notes
    └── VIVA_QUESTIONS.md       # 30+ Viva Voce Q&A Document
```

---

## 🚀 Execution & Setup Guide (Windows)

### Step 1: Open PowerShell / Terminal in Workspace Directory
```powershell
cd "d:\ai carrer recomendation"
```

### Step 2: Create and Activate Virtual Environment
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
*(If PowerShell displays an execution policy error, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first).*

### Step 3: Install Required Dependencies
Always use `python -m pip` to ensure installation into the active environment:
```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Step 4: Setup Environment Variables
Copy `.env.example` to `.env`:
```powershell
copy .env.example .env
```

### Step 5: (Optional) MySQL Database Setup
If using MySQL, ensure MySQL server is running and create the database:
```sql
CREATE DATABASE career_recommendation_db;
```
Update your `.env` file credentials (`DB_USER`, `DB_PASSWORD`).  
*Note: If MySQL is not installed, the application automatically uses SQLite fallback (`data/career_app.db`) without requiring any configuration!*

---

## ⚙️ Running ML Training & Application Pipeline

### 1. Generate Realistic Synthetic Dataset
```powershell
python src/generate_dataset.py
```
*(Generates 1,200 records at `data/career_dataset.csv`)*

### 2. Validate Dataset Integrity
```powershell
python src/validate_dataset.py
```

### 3. Train and Compare Machine Learning Models
```powershell
python src/train_model.py
```
*(Trains Logistic Regression, Decision Tree, Random Forest, KNN, SVM, and XGBoost, selecting the top F1-score model saved at `models/career_model.pkl`)*

### 4. Run Automated Test Suite
```powershell
python -m unittest discover -s tests
```

### 5. Launch Flask Web Application
```powershell
python app.py
```
Open your browser and navigate to:
**`http://127.0.0.1:5000`**

---

## 🛠️ Windows Troubleshooting Guide

| Issue / Error | Cause | Solution |
| :--- | :--- | :--- |
| `ModuleNotFoundError: No module named 'flask'` | Package installed in global interpreter instead of venv | Run `python -m pip install -r requirements.txt` using active venv interpreter |
| `PowerShell script activation disabled` | Restricted ExecutionPolicy | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` before activating venv |
| `mysql.connector.errors.ProgrammingError` | MySQL server not running or invalid password | Update credentials in `.env` or let app use automatic SQLite fallback |
| `Port 5000 already in use` | Another server using port 5000 | Modify `app.run(port=5001)` in `app.py` |
| `Trained model missing` | `models/career_model.pkl` not found | Run `python src/train_model.py` to train and save artifacts |

---

## 📑 Academic Documentation Included

- **Full Project Report:** `docs/PROJECT_REPORT.md` (27 comprehensive sections).
- **Presentation Slides:** `docs/PRESENTATION_SLIDES.md` (20 slides with speaker notes).
- **Viva Voce Preparation:** `docs/VIVA_QUESTIONS.md` (30+ questions & answers).
