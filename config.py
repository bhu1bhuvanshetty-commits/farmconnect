import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'super-secret-farm-key')
    DATABASE_URL = os.environ.get('DATABASE_URL')

    if DATABASE_URL:
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    elif os.environ.get('VERCEL'):
        SQLALCHEMY_DATABASE_URI = 'sqlite:////tmp/farmconnect.db'
    else:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'farmconnect.db'}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or (
        '/tmp/uploads' if os.environ.get('VERCEL') else str(BASE_DIR / 'static' / 'uploads')
    )

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB limit

    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 465))
    MAIL_USE_SSL = os.environ.get('MAIL_USE_SSL', 'true').lower() in ('1', 'true', 'yes')
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'false').lower() in ('1', 'true', 'yes')
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get(
        'MAIL_DEFAULT_SENDER', 'FarmConnect Alerts <no-reply@farmconnect.local>'
    )
    MAIL_RECIPIENT = os.environ.get('MAIL_RECIPIENT')
