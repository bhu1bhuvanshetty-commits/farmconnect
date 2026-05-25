from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'farmer' or 'buyer'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    crops = db.relationship('Crop', backref='farmer', lazy=True)
    
    trust_score = db.Column(db.Float, default=85.0) # Default starting trust score
    total_sales = db.Column(db.Integer, default=0)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    
    @property
    def average_rating(self):
        ratings = Rating.query.filter_by(farmer_id=self.id).all()
        if not ratings:
            return 0
        return sum(r.stars for r in ratings) / len(ratings)


class Crop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.String(50), nullable=False) # e.g. "500 kg"
    price = db.Column(db.Float, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    contact_number = db.Column(db.String(20), nullable=False)
    image_path = db.Column(db.String(200), nullable=True)
    posted_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    predicted_price = db.Column(db.Float, nullable=True)
    quality_grade = db.Column(db.String(10), nullable=True) # A, B, C
    demand_level = db.Column(db.String(20), nullable=True) # High, Medium, Low
    
    valid_until = db.Column(db.DateTime, nullable=True)
    is_waste = db.Column(db.Boolean, default=False)
    waste_category = db.Column(db.String(50), nullable=True) # cattle_feed, biogas, compost
    emergency_pickup = db.Column(db.Boolean, default=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

class Rating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    buyer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    stars = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    farmer = db.relationship('User', foreign_keys=[farmer_id], backref='received_ratings')
    buyer = db.relationship('User', foreign_keys=[buyer_id], backref='given_ratings')
