import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = 'super-secret-farm-key'
    # Use /tmp on Vercel because the rest of the filesystem is read-only
    if os.environ.get('VERCEL'):
        SQLALCHEMY_DATABASE_URI = 'sqlite:////tmp/farmconnect.db'
    else:
        SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'farmconnect.db')
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    if os.environ.get('VERCEL'):
        UPLOAD_FOLDER = '/tmp/uploads'
    else:
        UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
        
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB limit
