# pyrefly: ignore [missing-import]
from flask import Blueprint, render_template, request, flash, redirect, url_for
from models import db, Feedback
from ai.predictor import predict_price

main_bp = Blueprint('main', __name__)

@main_bp.route('/home')
def index():
    return render_template('index.html')

@main_bp.route('/predict', methods=['GET', 'POST'])
def predict():
    prediction = None
    if request.method == 'POST':
        crop_name = request.form.get('crop_name')
        location = request.form.get('location')
        
        if crop_name and location:
            prediction = predict_price(crop_name, location)
            
    return render_template('predict.html', prediction=prediction)

@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')
        
        if name and email and message:
            new_feedback = Feedback(name=name, email=email, message=message)
            db.session.add(new_feedback)
            db.session.commit()
            flash('Your message has been sent successfully!', 'success')
            return redirect(url_for('main.contact'))
            
    return render_template('contact.html')
