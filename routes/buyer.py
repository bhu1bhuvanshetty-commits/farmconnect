from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Crop, Rating, User


from datetime import datetime

buyer_bp = Blueprint('buyer', __name__, url_prefix='/buyer')

@buyer_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'buyer':
        return redirect(url_for('main.index'))
    
    search_query = request.args.get('search', '')
    if search_query:
        crops = Crop.query.filter(Crop.name.ilike(f'%{search_query}%')).all()
    else:
        crops = Crop.query.all()
        
    return render_template('buyer_dashboard.html', crops=crops, search_query=search_query, now=datetime.utcnow())

@buyer_bp.route('/rate_farmer/<int:farmer_id>', methods=['POST'])
@login_required
def rate_farmer(farmer_id):
    if current_user.role != 'buyer':
        return redirect(url_for('main.index'))
    
    stars = request.form.get('stars', type=int)
    if not stars or stars < 1 or stars > 5:
        flash('Invalid rating value.', 'error')
        return redirect(url_for('buyer.dashboard'))
    
    farmer = User.query.get_or_404(farmer_id)
    if farmer.role != 'farmer':
        flash('User is not a farmer.', 'error')
        return redirect(url_for('buyer.dashboard'))
        
    rating = Rating.query.filter_by(buyer_id=current_user.id, farmer_id=farmer_id).first()
    if rating:
        rating.stars = stars
        flash('Rating updated successfully!', 'success')
    else:
        rating = Rating(buyer_id=current_user.id, farmer_id=farmer_id, stars=stars)
        db.session.add(rating)
        flash('Rating submitted successfully!', 'success')
        
    db.session.commit()
    return redirect(url_for('buyer.dashboard'))
