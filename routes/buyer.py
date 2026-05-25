from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Crop, Rating, User
from datetime import datetime
from math import radians, cos, sin, asin, sqrt
import random

def haversine(lon1, lat1, lon2, lat2):
    """
    Calculate the great circle distance in kilometers between two points 
    on the earth (specified in decimal degrees)
    """
    if None in [lon1, lat1, lon2, lat2]: return 9999
    # convert decimal degrees to radians 
    lon1, lat1, lon2, lat2 = map(radians, [float(lon1), float(lat1), float(lon2), float(lat2)])
    # haversine formula 
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a)) 
    r = 6371 # Radius of earth in kilometers
    return c * r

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

@buyer_bp.route('/waste-exchange')
@login_required
def waste_exchange():
    if current_user.role != 'buyer':
        return redirect(url_for('main.index'))
    return render_template('waste_exchange.html', now=datetime.utcnow())

@buyer_bp.route('/api/waste-exchange')
@login_required
def api_waste_exchange():
    if current_user.role != 'buyer':
        return jsonify({'error': 'Unauthorized'}), 401
        
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    
    # Get all waste crops
    waste_crops = Crop.query.filter_by(is_waste=True).all()
    
    results = []
    for crop in waste_crops:
        # Distance calculation
        distance = haversine(lng, lat, crop.longitude, crop.latitude) if lat and lng and crop.latitude and crop.longitude else 0
        
        # Filter for 12km radius (if coordinates are provided)
        if (lat and lng and distance <= 12) or (not lat):
            results.append({
                'id': crop.id,
                'name': crop.name,
                'quantity': crop.quantity,
                'price': crop.price,
                'location': crop.location,
                'distance': round(distance, 1),
                'waste_category': crop.waste_category,
                'emergency_pickup': crop.emergency_pickup,
                'contact_number': crop.contact_number,
                'farmer_name': crop.farmer.name,
                'image_path': crop.image_path,
                'posted_at': crop.posted_at.strftime('%b %d, %Y')
            })
            
    # Sort by distance
    results.sort(key=lambda x: x['distance'])
    return jsonify(results)

@buyer_bp.route('/api/nearby-crops')
@login_required
def api_nearby_crops():
    if current_user.role != 'buyer':
        return jsonify({'error': 'Unauthorized'}), 401
        
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    radius = request.args.get('radius', default=12.0, type=float)
    
    crops = Crop.query.filter_by(is_waste=False).all()
    
    results = []
    for crop in crops:
        distance = haversine(lng, lat, crop.longitude, crop.latitude) if lat and lng and crop.latitude and crop.longitude else 9999
        
        # Only return crops within the radius, or all if no lat/lng provided
        if (lat and lng and distance <= radius) or (not lat):
            results.append({
                'id': crop.id,
                'name': crop.name,
                'quantity': crop.quantity,
                'price': crop.price,
                'location': crop.location,
                'latitude': crop.latitude,
                'longitude': crop.longitude,
                'distance': round(distance, 1) if distance != 9999 else None,
                'quality_grade': crop.quality_grade,
                'demand_level': crop.demand_level,
                'farmer_name': crop.farmer.name,
                'farmer_trust_score': crop.farmer.trust_score,
                'image_path': crop.image_path,
                'posted_at': crop.posted_at.strftime('%b %d, %Y')
            })
            
    # Sort by distance, putting null distances at the end
    results.sort(key=lambda x: (x['distance'] is None, x['distance']))
    return jsonify(results)
