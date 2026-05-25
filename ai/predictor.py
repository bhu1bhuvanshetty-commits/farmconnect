import random
import datetime

def train_dummy_model():
    print("Dummy model trained.")

def get_region_multiplier(state):
    state_multipliers = {
        'karnataka': 1.1,
        'maharashtra': 1.15,
        'punjab': 0.9,
        'haryana': 0.95,
        'tamil nadu': 1.05,
        'kerala': 1.2
    }
    return state_multipliers.get(state.lower(), 1.0)

def predict_price(crop_name, state, district):
    crop_name_lower = crop_name.lower().strip()
    
    base_prices = {
        'wheat': 25.0,
        'rice': 40.0,
        'tomato': 18.0,
        'potato': 20.0,
        'onion': 25.0,
        'apple': 100.0,
        'mango': 150.0,
        'coffee': 350.0,
        'cotton': 60.0,
        'sugarcane': 4.0
    }
    
    base_price = base_prices.get(crop_name_lower, 50.0)
    region_multiplier = get_region_multiplier(state)
    
    current_month = datetime.datetime.now().month
    seasonal_multiplier = 1.15 if 4 <= current_month <= 8 else 0.95
    
    final_price = base_price * region_multiplier * seasonal_multiplier
    variance = random.uniform(-0.05, 0.05)
    current_price = round(final_price * (1 + variance), 2)
    
    historical_data = []
    labels = []
    trend_val = final_price * random.uniform(0.7, 1.3) # Start from a random point 6 months ago
    
    for i in range(5, -1, -1):
        month = (current_month - i - 1) % 12 + 1
        month_name = datetime.date(2000, month, 1).strftime('%b')
        labels.append(month_name)
        
        past_variance = random.uniform(-0.1, 0.15)
        past_price = trend_val + (final_price - trend_val) * ((6-i)/6)
        historical_data.append(round(past_price * (1 + past_variance), 2))
        
    historical_data[-1] = current_price
    
    trend_direction = "Increasing" if current_price > historical_data[0] else "Decreasing"
    trend_percentage = round(abs(current_price - historical_data[0]) / historical_data[0] * 100, 1)
    
    min_price = min(historical_data)
    max_price = max(historical_data)
    
    demand_level = "High" if trend_direction == "Increasing" else "Moderate"
    
    if trend_direction == "Increasing":
        insight = f"Prices for {crop_name.capitalize()} have been rising by {trend_percentage}% over the last 6 months in {state.capitalize()}. Market demand is currently high."
        best_time = "Sell immediately to capture peak prices"
    else:
        insight = f"{crop_name.capitalize()} prices usually drop during this season. Consider cold storage or value addition if possible."
        best_time = "Hold stock for 1-2 months"
        
    markets = [f"{district.capitalize()} Central Mandi", f"{state.capitalize()} APMC Market", "Direct to Consumer Online", "Local Farmers Co-op"]
    
    return {
        'current_price': current_price,
        'labels': labels,
        'historical_data': historical_data,
        'trend': trend_direction,
        'trend_percentage': trend_percentage,
        'min_price': min_price,
        'max_price': max_price,
        'demand_level': demand_level,
        'insight': insight,
        'best_time': best_time,
        'nearby_markets': random.sample(markets, 2)
    }
