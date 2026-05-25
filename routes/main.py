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
    prediction_data = None
    crop_name = None
    place = None
    state_name = None
    if request.method == 'POST':
        crop_name = request.form.get('crop_name', '').strip()
        state = request.form.get('state', '').strip()
        district = request.form.get('district', '').strip()
        
        if crop_name and state and district:
            prediction_data = predict_price(crop_name, state, district)
            place = f"{district}, {state}"
            state_name = state
            
    return render_template('predict.html', prediction=prediction_data, crop_name=crop_name, place=place, state=state_name)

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
