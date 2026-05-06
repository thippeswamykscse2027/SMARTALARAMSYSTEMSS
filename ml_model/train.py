import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pickle
import os

def train_initial_model():
    print("Initializing dummy data for model training...")
    # Generate some normal-looking sensor data
    data = {
        'temperature': np.random.normal(25, 2, 100).tolist() + [45, 50], # Normal + anomaly
        'humidity': np.random.normal(45, 5, 100).tolist() + [90, 95],   # Normal + anomaly
        'pressure': np.random.normal(1013, 2, 100).tolist() + [1050, 980] # Normal + anomaly
    }
    df = pd.DataFrame(data)
    
    # Save the initial data
    df.to_csv('ml_model/iot_data.csv', index=False)
    
    print("Training Isolation Forest model...")
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(df)
    
    model = IsolationForest(contamination=0.05, random_state=42)
    model.fit(scaled_data)
    
    # Save model and scaler
    with open('ml_model/model.pkl', 'wb') as f:
        pickle.dump(model, f)
    with open('ml_model/scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)
    
    print("✓ Model and Scaler saved successfully.")

if __name__ == "__main__":
    if not os.path.exists('ml_model'):
        os.makedirs('ml_model')
    train_initial_model()
