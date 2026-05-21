from flask import Flask, redirect, url_for
from config import Config
from models import db
from flask_login import LoginManager
from dotenv import load_dotenv
import os

load_dotenv()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize extensions
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    from models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from routes.auth import auth_bp
    from routes.farmer import farmer_bp
    from routes.buyer import buyer_bp
    from routes.main import main_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(farmer_bp)
    app.register_blueprint(buyer_bp)
    app.register_blueprint(main_bp)

    @app.route('/')
    def index():
        return redirect(url_for('main.index'))

    with app.app_context():
        db.create_all()
        # Create dummy data here if needed
        from ai.predictor import train_dummy_model
        train_dummy_model()

    return app

app = create_app()

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=False,
    )
