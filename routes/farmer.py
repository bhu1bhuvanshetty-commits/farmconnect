from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from models import db, Crop
import os
from werkzeug.utils import secure_filename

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

    new_crop = Crop(
        farmer_id=current_user.id,
        name=name,
        quantity=quantity,
        price=price,
        location=location,
        contact_number=contact_number,
        image_path=image_path
    )
    db.session.add(new_crop)
    db.session.commit()
    flash('Crop added successfully!', 'success')
    return redirect(url_for('farmer.dashboard'))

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
