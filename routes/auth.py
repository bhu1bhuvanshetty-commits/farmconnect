from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User
import smtplib
import threading
from email.mime.text import MIMEText

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

def notify_admin_login(user, action="logged in"):
    def send_email():
        # WARNING: To make this work, you must replace these with a real Gmail address and an App Password!
        sender_email = "your_email@gmail.com"  
        sender_password = "your_app_password"  
        receiver_email = "bhu1bhuvanshetty@gmail.com"
        
        if sender_email == "your_email@gmail.com":
            print("Email notification skipped: Please set sender_email and sender_password in routes/auth.py")
            return

        subject = f"FarmConnect Alert: {user.role.capitalize()} {action}"
        body = f"Hello,\n\nA {user.role} just {action} on FarmConnect.\n\nName: {user.name}\nEmail: {user.email}\nRole: {user.role}\n\nFarmConnect System"
        
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = "FarmConnect Alerts"
        msg['To'] = receiver_email
        
        try:
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(sender_email, sender_password)
                server.sendmail(sender_email, receiver_email, msg.as_string())
                print(f"Admin notification email sent successfully for {user.email}!")
        except Exception as e:
            print(f"Error sending email: {e}")

    # Run in a background thread so the user doesn't have to wait for the email to send
    threading.Thread(target=send_email).start()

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
        if role == 'farmer':
            return redirect(url_for('farmer.dashboard'))
        else:
            return redirect(url_for('buyer.dashboard'))

    return render_template('signup.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))
