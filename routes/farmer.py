from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify
import random
from flask_login import login_required, current_user
from models import db, Crop
import os
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta

farmer_bp = Blueprint('farmer', __name__, url_prefix='/farmer')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}

@farmer_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'farmer':
        return redirect(url_for('main.index'))
    crops = Crop.query.filter_by(farmer_id=current_user.id).all()
    return render_template('farmer_dashboard.html', crops=crops)

@farmer_bp.route('/add_crop', methods=['POST'])
@login_required
def add_crop():
    if current_user.role != 'farmer':
        return redirect(url_for('main.index'))

    name = request.form.get('name')
    quantity = request.form.get('quantity')
    price_raw = request.form.get('price')
    location = request.form.get('location')
    contact_number = request.form.get('contact_number')

    if not all([name, quantity, price_raw, location, contact_number]):
        flash('All fields are required.', 'error')
        return redirect(url_for('farmer.dashboard'))

    try:
        price = float(price_raw)
    except ValueError:
        flash('Invalid price value. Please enter a valid number.', 'error')
        return redirect(url_for('farmer.dashboard'))

    image = request.files.get('image')
    image_path = None

    if image and allowed_file(image.filename):
        filename = secure_filename(image.filename)
        # Create unique filename
        filename = f"{current_user.id}_{filename}"
        image.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
        image_path = f"uploads/{filename}"

    predicted_price_raw = request.form.get('predicted_price')
    quality_grade = request.form.get('quality_grade', 'B')
    demand_level = request.form.get('demand_level', 'Medium')
    
    validity_days_raw = request.form.get('validity_days', '7')
    is_waste = request.form.get('is_waste') == 'on'
    waste_category = request.form.get('waste_category')
    emergency_pickup = request.form.get('emergency_pickup') == 'on'
    lat_raw = request.form.get('latitude')
    lng_raw = request.form.get('longitude')
    
    latitude = None
    longitude = None
    try:
        if lat_raw: latitude = float(lat_raw)
        if lng_raw: longitude = float(lng_raw)
    except ValueError:
        pass
    try:
        predicted_price = float(predicted_price_raw) if predicted_price_raw else None
    except ValueError:
        predicted_price = None

    try:
        validity_days = int(validity_days_raw)
    except ValueError:
        validity_days = 7
        
    valid_until = datetime.utcnow() + timedelta(days=validity_days)

    new_crop = Crop(
        farmer_id=current_user.id,
        name=name,
        quantity=quantity,
        price=price,
        location=location,
        contact_number=contact_number,
        image_path=image_path,
        predicted_price=predicted_price,
        quality_grade=quality_grade,
        demand_level=demand_level,
        valid_until=valid_until,
        is_waste=is_waste,
        waste_category=waste_category,
        emergency_pickup=emergency_pickup,
        latitude=latitude,
        longitude=longitude
    )
    db.session.add(new_crop)
    db.session.commit()
    flash('Crop added successfully!', 'success')
    return redirect(url_for('farmer.dashboard'))

@farmer_bp.route('/api/predict-price', methods=['POST'])
@login_required
def predict_price():
    data = request.get_json()
    crop_name = data.get('crop_name', '')
    quantity = data.get('quantity', '')
    location = data.get('location', '')
    
    # Mock AI logic for price prediction
    base_price = 50.0
    if 'tomato' in crop_name.lower():
        base_price = 25.0
    elif 'potato' in crop_name.lower():
        base_price = 20.0
    elif 'wheat' in crop_name.lower():
        base_price = 35.0
        
    random_factor = random.uniform(0.9, 1.2)
    predicted_price = round(base_price * random_factor, 2)
    
    demand = 'High' if random_factor > 1.05 else 'Medium' if random_factor > 0.95 else 'Low'
    
    return jsonify({
        'predicted_price': predicted_price,
        'demand_level': demand
    })

@farmer_bp.route('/delete_crop/<int:crop_id>', methods=['POST'])
@login_required
def delete_crop(crop_id):
    if current_user.role != 'farmer':
        return redirect(url_for('main.index'))
    
    crop = Crop.query.get_or_404(crop_id)
    if crop.farmer_id == current_user.id:
        db.session.delete(crop)
        db.session.commit()
        flash('Crop deleted successfully.', 'success')
    return redirect(url_for('farmer.dashboard'))
