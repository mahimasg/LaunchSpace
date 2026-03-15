import pandas as pd
import numpy as np
import random
import os

def generate_synthetic_data(samples=1000):
    """
    Generates a realistic dataset of product launches.
    Features: price, marketing_budget, competition_level, sentiment, demand, 
    plus category-specific specs (normalized).
    """
    data = []
    
    categories = ['mobile', 'bag', 'electronics']
    
    for _ in range(samples):
        cat = random.choice(categories)
        price = random.uniform(20, 2000)
        budget = random.uniform(5, 500)
        competition = random.uniform(0.1, 1.0)
        sentiment = random.uniform(0.1, 1.0)
        demand = random.uniform(10, 100)
        
        # Category specific feature (spec_score)
        # Represents how high-end/competitive the technical specs are
        spec_score = random.uniform(0.3, 0.95)
        
        # Logic for success calculation (hidden ground truth)
        # Higher budget, lower price (relative to cat), high sentiment, high demand = Success
        base_prob = (
            (budget / 500) * 0.3 + 
            (sentiment) * 0.25 + 
            (demand / 100) * 0.2 + 
            (spec_score) * 0.15 -
            (competition * 0.1) -
            (price / 3000) * 0.1
        )
        
        # Add some noise
        base_prob += random.uniform(-0.1, 0.1)
        success_prob = max(0, min(1, base_prob))
        
        data.append({
            "category": cat,
            "price": price,
            "marketing_budget": budget,
            "competition_level": competition,
            "sentiment": sentiment,
            "demand": demand,
            "spec_score": spec_score,
            "success_probability": success_prob,
            "target": 1 if success_prob > 0.6 else 0
        })
    
    df = pd.DataFrame(data)
    
    # Save to CSV
    os.makedirs('backend/data', exist_ok=True)
    df.to_csv('backend/data/historical_launches.csv', index=False)
    print(f"Generated {samples} samples in backend/data/historical_launches.csv")
    return df

if __name__ == "__main__":
    generate_synthetic_data()
