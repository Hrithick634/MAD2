import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    CACHE_EXPIRY = 300
    
    CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
    CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
    
    db_url = os.getenv('CUSTOM_DATABASE_URL', 'sqlite:///parking_app.db')
    DATABASE_URL = db_url if db_url.startswith('sqlite') else 'sqlite:///parking_app.db'
    
    EXPORT_DIR = os.path.join(os.path.dirname(__file__), 'exports')
