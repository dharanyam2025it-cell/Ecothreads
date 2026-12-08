import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'ecothreads-super-secret-key-2026')
    MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
    DB_NAME = os.environ.get('DB_NAME', 'ecothreads_db')
    
    # Upload configurations
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
    
    # Secure Default Admin Credentials
    ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@ecothreads.org')
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')
    ADMIN_NAME = 'EcoThreads Admin'
