import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import joblib
import os

def train_launch_predictor():
    print("Loading historical data...")
    if not os.path.exists('backend/data/historical_launches.csv'):
        from data_factory import generate_synthetic_data
        df = generate_synthetic_data()
    else:
        df = pd.read_csv('backend/data/historical_launches.csv')
    
    # Preprocessing
    le = LabelEncoder()
    df['category_encoded'] = le.fit_transform(df['category'])
    
    X = df.drop(['success_probability', 'target', 'category'], axis=1)
    y = df['target']
    # If we want probability regression instead:
    # y = df['success_probability']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training XGBoost Classifier...")
    model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        objective='binary:logistic',
        random_state=42
    )
    
    model.fit(X_train, y_train)
    
    # Accuracy check
    score = model.score(X_test, y_test)
    print(f"Model accuracy on test set: {score:.2%}")
    
    # Save model and artifacts
    os.makedirs('backend/models', exist_ok=True)
    joblib.dump(model, 'backend/models/success_predictor.joblib')
    joblib.dump(le, 'backend/models/category_encoder.joblib')
    
    # Feature Importance
    importance = model.feature_importances_
    features = X.columns
    f_importance = dict(zip(features, [float(i) for i in importance]))
    joblib.dump(f_importance, 'backend/models/feature_importance.joblib')
    
    print("Model and artifacts saved in backend/models/")
    return model

if __name__ == "__main__":
    train_launch_predictor()
