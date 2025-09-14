from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
import logging
import uvicorn
import threading
import time
import queue
import joblib
import numpy as np
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ThreatDetectionService")

app = FastAPI(title="Threat Detection Service")

# In-memory queue for telemetry
data_queue = queue.Queue()

# In-memory store for detected anomalies (for dashboard)
detected_anomalies: List[Dict[str, Any]] = []

# Example telemetry schema
class TelemetryEvent(BaseModel):
    failed_logins: int
    ip_reputation: float
    hour_of_day: int
    role_admin: int
    # Add more fields as needed

# Load anomaly detection model
class AnomalyDetector:
    def __init__(self):
        if os.path.exists('anomaly_model.joblib'):
            self.model = joblib.load('anomaly_model.joblib')
            logger.info("Loaded anomaly_model.joblib for real anomaly detection.")
        else:
            self.model = None
            logger.warning("anomaly_model.joblib not found. Anomaly detection is disabled.")

    def predict(self, event: Dict[str, Any]) -> bool:
        if not self.model:
            return False
        features = np.array([
            event.get('failed_logins', 0),
            event.get('ip_reputation', 1.0),
            event.get('hour_of_day', 12),
            event.get('role_admin', 0)
        ]).reshape(1, -1)
        return self.model.predict(features)[0] == -1  # -1 means anomaly

anomaly_detector = AnomalyDetector()

# Background worker for processing telemetry
def telemetry_worker():
    while True:
        event = data_queue.get()
        if event is None:
            break
        logger.info(f"Processing event: {event}")
        # Run anomaly detection
        if anomaly_detector.predict(event):
            logger.warning(f"Anomaly detected: {event}")
            detected_anomalies.append({"event": event, "timestamp": time.time()})
        data_queue.task_done()

worker_thread = threading.Thread(target=telemetry_worker, daemon=True)
worker_thread.start()

@app.post("/ingest")
def ingest_telemetry(events: List[TelemetryEvent]):
    for event in events:
        data_queue.put(event.dict())
    logger.info(f"Received {len(events)} telemetry events.")
    return {"status": "accepted", "count": len(events)}

@app.get("/anomalies")
def get_anomalies():
    # Return the most recent 50 anomalies
    return {"anomalies": detected_anomalies[-50:]}

@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
