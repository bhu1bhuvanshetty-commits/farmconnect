import random

def train_dummy_model():
    # In a real app, this would train a scikit-learn model
    # For now, we'll just mock it.
    print("Dummy model trained.")

def predict_price(crop_name, location):
    # Mock prediction logic based on crop and location
    base_prices = {
        'wheat': 25,
        'rice': 40,
        'tomato': 30,
        'potato': 20,
        'onion': 25,
        'apple': 100,
        'mango': 150
    }
    
    crop_name_lower = crop_name.lower()
    base_price = base_prices.get(crop_name_lower, 50) # default 50
    
    # Add some random variance based on "location"
    variance = random.uniform(-0.2, 0.3)
    predicted_price = base_price * (1 + variance)
    return round(predicted_price, 2)
