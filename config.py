import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_ai_career_secret_key_2026')
    
    # MySQL Settings
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'career_recommendation_db')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    
    # SQLite Fallback path
    SQLITE_DB_PATH = os.path.join(BASE_DIR, 'data', 'career_app.db')
    
    # File Paths
    DATASET_PATH = os.path.join(BASE_DIR, 'data', 'career_dataset.csv')
    MODEL_PATH = os.path.join(BASE_DIR, 'models', 'career_model.pkl')
    PREPROCESSING_PATH = os.path.join(BASE_DIR, 'models', 'preprocessing.pkl')
    EVALUATION_PATH = os.path.join(BASE_DIR, 'models', 'evaluation_results.json')
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload size
