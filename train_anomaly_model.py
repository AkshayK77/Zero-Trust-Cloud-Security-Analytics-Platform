import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib

# Load data
print("Loading sample_telemetry.csv...")
df = pd.read_csv('sample_telemetry.csv')

# Train model
print("Training Isolation Forest model...")
model = IsolationForest(contamination=0.2, random_state=42)
model.fit(df)

# Save model
joblib.dump(model, 'anomaly_model.joblib')
print('Model saved as anomaly_model.joblib')
