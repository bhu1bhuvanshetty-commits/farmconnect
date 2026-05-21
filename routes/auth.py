from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User
import smtplib
import threading
from email.mime.text import MIMEText

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

def notify_admin_login(user, action="logged in"):
    def send_email():
        sender_email = current_app.config.get('MAIL_USERNAME')
        sender_password = current_app.config.get('MAIL_PASSWORD')
        receiver_email = current_app.config.get('MAIL_RECIPIENT')

        if not sender_email or not sender_password or not receiver_email:
            print('Email notification skipped: MAIL_USERNAME, MAIL_PASSWORD, or MAIL_RECIPIENT is not configured.')
            return

        subject = f"FarmConnect Alert: {user.role.capitalize()} {action}"
        body = (
            f"Hello,\n\nA {user.role} just {action} on FarmConnect.\n\n"
            f"Name: {user.name}\nEmail: {user.email}\nRole: {user.role}\n\nFarmConnect System"
        )

        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = current_app.config.get('MAIL_DEFAULT_SENDER')
        msg['To'] = receiver_email

        mail_server = current_app.config.get('MAIL_SERVER')
        mail_port = current_app.config.get('MAIL_PORT')
        use_ssl = current_app.config.get('MAIL_USE_SSL', True)
        use_tls = current_app.config.get('MAIL_USE_TLS', False)

        try:
            if use_ssl:
                with smtplib.SMTP_SSL(mail_server, mail_port) as server:
                    server.login(sender_email, sender_password)
                    server.sendmail(sender_email, receiver_email, msg.as_string())
            else:
                with smtplib.SMTP(mail_server, mail_port) as server:
                    if use_tls:
                        server.starttls()
                    server.login(sender_email, sender_password)
                    server.sendmail(sender_email, receiver_email, msg.as_string())
            print(f"Admin notification email sent successfully for {user.email}!")
        except Exception as e:
            print(f"Error sending email: {e}")

    threading.Thread(target=send_email, daemon=True).start()


def send_welcome_email(user):
    def send_email():
        sender_email = current_app.config.get('MAIL_USERNAME')
        sender_password = current_app.config.get('MAIL_PASSWORD')
        receiver_email = user.email

        if not sender_email or not sender_password:
            print('Welcome email skipped: MAIL_USERNAME or MAIL_PASSWORD is not configured.')
            return

        subject = "Welcome to FarmConnect AI+ Marketplace!"
        body = (
            f"Hello {user.name},\n\nWelcome to FarmConnect! We are thrilled to have you on board as a {user.role}.\n\n"
            "You can now start exploring AI-driven features like Voice Uploads, Quality Analysis, and Price Predictions to get the best out of your agricultural trading.\n\n"
            "Happy Farming,\nThe FarmConnect Team"
        )

        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = current_app.config.get('MAIL_DEFAULT_SENDER')
        msg['To'] = receiver_email

        mail_server = current_app.config.get('MAIL_SERVER')
        mail_port = current_app.config.get('MAIL_PORT')
        use_ssl = current_app.config.get('MAIL_USE_SSL', True)
        use_tls = current_app.config.get('MAIL_USE_TLS', False)

        try:
            if use_ssl:
                with smtplib.SMTP_SSL(mail_server, mail_port) as server:
                    server.login(sender_email, sender_password)
                    server.sendmail(sender_email, receiver_email, msg.as_string())
            else:
                with smtplib.SMTP(mail_server, mail_port) as server:
                    if use_tls:
                        server.starttls()
                    server.login(sender_email, sender_password)
                    server.sendmail(sender_email, receiver_email, msg.as_string())
            print(f"Welcome email sent successfully to {user.email}!")
        except Exception as e:
            print(f"Error sending welcome email: {e}")

    threading.Thread(target=send_email, daemon=True).start()

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'farmer':
            return redirect(url_for('farmer.dashboard'))
        else:
            return redirect(url_for('buyer.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            notify_admin_login(user, action="logged in")
            if user.role == 'farmer':
                return redirect(url_for('farmer.dashboard'))
            else:
                return redirect(url_for('buyer.dashboard'))
        else:
            flash('Login failed. Check email and password.', 'error')

    return render_template('login.html')

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role') # 'farmer' or 'buyer'

        if not all([name, email, password, role]):
            flash('All fields are required.', 'error')
            return redirect(url_for('auth.signup'))

        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email already registered.', 'error')
            return redirect(url_for('auth.signup'))

        hashed_password = generate_password_hash(password)
        new_user = User(name=name, email=email, password_hash=hashed_password, role=role)
        db.session.add(new_user)
        db.session.commit()

        login_user(new_user)
        notify_admin_login(new_user, action="signed up and logged in")
        send_welcome_email(new_user)
        if role == 'farmer':
            return redirect(url_for('farmer.dashboard'))
        else:
            return redirect(url_for('buyer.dashboard'))

    return render_template('signup.html')

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        email = request.form.get('email')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')

        if not email or not new_password or not confirm_password:
            flash('All fields are required.', 'error')
            return redirect(url_for('auth.forgot_password'))

        if new_password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('auth.forgot_password'))

        user = User.query.filter_by(email=email).first()
        if user:
            user.password_hash = generate_password_hash(new_password)
            db.session.commit()
            flash('Your password has been successfully reset. You can now login.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('No account found with that email address.', 'error')
            return redirect(url_for('auth.forgot_password'))

    return render_template('forgot_password.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))
