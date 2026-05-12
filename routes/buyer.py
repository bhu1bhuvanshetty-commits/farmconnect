from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from models import Crop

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
        
    return render_template('buyer_dashboard.html', crops=crops, search_query=search_query)
