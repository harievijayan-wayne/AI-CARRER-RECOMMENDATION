import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from config import Config
from src.db_helper import (
    init_db, create_user, get_user_by_email, get_user_by_id,
    save_assessment, save_prediction, save_skill_gap,
    get_latest_prediction, get_user_history, get_latest_assessment
)
from src.prediction import predictor_instance
from src.explainability import generate_explanation
from src.skill_gap import analyze_skill_gap
from src.roadmap import generate_roadmap
from src.project_recommender import get_recommended_projects
from src.resume_analyzer import parse_resume

app = Flask(__name__)
app.config.from_object(Config)

# Ensure upload directory exists
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

# Initialize Database tables
with app.app_context():
    init_db()

# Helper decorator for login protection
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Please fill in all fields.', 'danger')
            return render_template('login.html')

        user = get_user_by_email(email)
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            flash(f"Welcome back, {user['name']}!", 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password. Please try again.', 'danger')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not name or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html')

        existing_user = get_user_by_email(email)
        if existing_user:
            flash('An account with this email already exists.', 'warning')
            return render_template('register.html')

        password_hash = generate_password_hash(password)
        try:
            user_id = create_user(name, email, password_hash)
            session['user_id'] = user_id
            session['user_name'] = name
            flash('Registration successful! Welcome to CareerAI.', 'success')
            return redirect(url_for('assessment'))
        except Exception as e:
            flash('An error occurred during registration. Please try again.', 'danger')

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/profile')
@login_required
def profile():
    user = get_user_by_id(session['user_id'])
    return render_template('profile.html', user=user)

@app.route('/assessment')
@login_required
def assessment():
    return render_template('assessment.html')

@app.route('/assessment/submit', methods=['POST'])
@login_required
def submit_assessment():
    try:
        user_id = session['user_id']
        form = request.form

        # Skill Ratings 1-5 validation
        skill_fields = [
            'python', 'java', 'cpp', 'javascript', 'sql_skill', 
            'machine_learning', 'deep_learning', 'data_analysis', 'web_development', 
            'cloud_computing', 'cybersecurity', 'git_github', 'mathematics', 
            'statistics', 'quantitative_aptitude', 'logical_reasoning', 'problem_solving', 
            'communication', 'teamwork', 'presentation', 'leadership', 'ai_interest', 
            'data_interest', 'software_interest', 'web_interest', 'cloud_interest', 
            'security_interest'
        ]

        data = {}
        for field in skill_fields:
            val = int(form.get(field, 3))
            data[field] = min(5, max(1, val))

        # Academic & Counts validation
        data['cgpa'] = min(10.0, max(0.0, float(form.get('cgpa', 8.0))))
        data['technical_courses'] = max(0, int(form.get('technical_courses', 1)))
        data['number_of_projects'] = max(0, int(form.get('number_of_projects', 1)))
        data['ai_ml_projects'] = max(0, int(form.get('ai_ml_projects', 0)))
        data['data_projects'] = max(0, int(form.get('data_projects', 0)))
        data['web_projects'] = max(0, int(form.get('web_projects', 0)))
        data['software_projects'] = max(0, int(form.get('software_projects', 0)))
        data['number_of_certifications'] = max(0, int(form.get('number_of_certifications', 0)))
        data['preferred_domain'] = form.get('preferred_domain', 'AI')

        # 1. Save Assessment in Database
        assessment_id = save_assessment(user_id, data)

        # 2. Run Machine Learning Career Prediction
        if not predictor_instance.is_ready():
            # Attempt to auto-train if missing
            from src.train_model import train_and_evaluate_models
            train_and_evaluate_models()

        prediction = predictor_instance.predict(data)

        # 3. Save Prediction to Database
        save_prediction(
            user_id, assessment_id,
            prediction['top_career'], prediction['top_2_career'], prediction['top_3_career'],
            prediction['suitability_score'], prediction['rankings']
        )

        # 4. Generate & Save Skill Gap Analysis
        gap_data = analyze_skill_gap(prediction['top_career'], data)
        save_skill_gap(user_id, assessment_id, prediction['top_career'], gap_data['strong_skills'], gap_data['weak_skills'])

        flash('Career recommendation calculated successfully!', 'success')
        return redirect(url_for('results'))

    except Exception as e:
        flash(f'Error processing assessment: {str(e)}', 'danger')
        return redirect(url_for('assessment'))

@app.route('/results')
@login_required
def results():
    user_id = session['user_id']
    pred = get_latest_prediction(user_id)
    if not pred:
        flash('No career assessment found. Please complete the assessment first.', 'info')
        return redirect(url_for('assessment'))

    assessment_data = get_latest_assessment(user_id)
    xai = generate_explanation(pred['top_career'], assessment_data or {})

    prediction_payload = {
        'top_career': pred['top_career'],
        'top_2_career': pred['top_2_career'],
        'top_3_career': pred['top_3_career'],
        'suitability_score': pred['suitability_score'],
        'rankings': pred['score_breakdown']
    }

    return render_template('results.html', prediction=prediction_payload, xai=xai)

@app.route('/skill-gap')
@login_required
def skill_gap():
    user_id = session['user_id']
    pred = get_latest_prediction(user_id)
    if not pred:
        flash('Please complete your career assessment first.', 'warning')
        return redirect(url_for('assessment'))

    assessment_data = get_latest_assessment(user_id)
    gap_data = analyze_skill_gap(pred['top_career'], assessment_data or {})
    return render_template('skill_gap.html', gap_data=gap_data)

@app.route('/roadmap')
@login_required
def roadmap():
    user_id = session['user_id']
    pred = get_latest_prediction(user_id)
    if not pred:
        flash('Please complete your career assessment first.', 'warning')
        return redirect(url_for('assessment'))

    assessment_data = get_latest_assessment(user_id)
    roadmap_data = generate_roadmap(pred['top_career'], assessment_data or {})
    return render_template('roadmap.html', roadmap_data=roadmap_data)

@app.route('/projects')
@login_required
def project_recommendations():
    user_id = session['user_id']
    pred = get_latest_prediction(user_id)
    top_career = pred['top_career'] if pred else 'AI Engineer'
    projects = get_recommended_projects(top_career)
    return render_template('projects.html', career=top_career, projects=projects)

@app.route('/resume', methods=['GET'])
@login_required
def resume():
    return render_template('resume.html', resume_analysis=None)

@app.route('/resume/upload', methods=['POST'])
@login_required
def upload_resume():
    if 'resume' not in request.files:
        flash('No file selected.', 'danger')
        return redirect(url_for('resume'))

    file = request.files['resume']
    if file.filename == '':
        flash('No file selected.', 'danger')
        return redirect(url_for('resume'))

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ['.pdf', '.docx']:
        flash('Invalid file format. Please upload a PDF or DOCX file.', 'danger')
        return redirect(url_for('resume'))

    filename = secure_filename(file.filename)
    filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
    file.save(filepath)

    try:
        analysis = parse_resume(filepath)
        flash('Resume parsed successfully!', 'success')
        return render_template('resume.html', resume_analysis=analysis)
    except Exception as e:
        flash(f'Failed to process resume file: {str(e)}', 'danger')
        return redirect(url_for('resume'))

@app.route('/dashboard')
@login_required
def dashboard():
    user = get_user_by_id(session['user_id'])
    pred = get_latest_prediction(session['user_id'])

    prediction_payload = None
    if pred:
        prediction_payload = {
            'top_career': pred['top_career'],
            'top_2_career': pred['top_2_career'],
            'top_3_career': pred['top_3_career'],
            'suitability_score': pred['suitability_score'],
            'rankings': pred['score_breakdown']
        }

    return render_template('dashboard.html', user=user, prediction=prediction_payload)

@app.route('/history')
@login_required
def history():
    user_id = session['user_id']
    hist = get_user_history(user_id)
    return render_template('history.html', history=hist)

@app.route('/career-catalog')
def career_catalog():
    return render_template('career_info.html')

if __name__ == '__main__':
    # Ensure model exists before running app
    if not predictor_instance.is_ready():
        print("[!] Model missing on startup. Running initial ML model training...")
        from src.train_model import train_and_evaluate_models
        train_and_evaluate_models()

    print("\n[🚀 SERVER STARTUP] AI Career Recommendation System running on http://127.0.0.1:5000\n")
    app.run(host='127.0.0.1', port=5000, debug=True)
