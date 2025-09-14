from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import logging
import uvicorn
import threading

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PurpleTeamService")

# Example MITRE ATT&CK TTP mapping
MITRE_TTP = {
    "Initial Access": ["T1078", "T1190"],
    "Lateral Movement": ["T1021", "T1086"],
    "Privilege Escalation": ["T1068", "T1134"],
    "Exfiltration": ["T1041", "T1020"],
}

app = FastAPI(title="Purple Team Service")

# In-memory store for campaign results
campaign_results: Dict[str, List[Dict]] = {}

class CampaignRequest(BaseModel):
    name: str
    ttp_sequence: Optional[List[str]] = None

class Campaign:
    def __init__(self, name: str, ttp_sequence: List[str]):
        self.name = name
        self.ttp_sequence = ttp_sequence
        self.evidence = []

    def run(self):
        logger.info(f"Running campaign: {self.name}")
        for ttp in self.ttp_sequence:
            logger.info(f"Executing TTP: {ttp}")
            # Simulate TTP execution (placeholder)
            result = self.simulate_ttp(ttp)
            self.evidence.append({"ttp": ttp, "result": result})
        logger.info(f"Campaign {self.name} complete. Evidence collected.")

    def simulate_ttp(self, ttp: str) -> str:
        # Placeholder for real adversary emulation logic
        return f"Simulated {ttp}"

    def get_evidence(self) -> List[Dict]:
        return self.evidence

def run_campaign_async(name: str, ttp_sequence: List[str]):
    campaign = Campaign(name, ttp_sequence)
    campaign.run()
    campaign_results[name] = campaign.get_evidence()

@app.post("/run_campaign")
def run_campaign(req: CampaignRequest):
    ttp_sequence = req.ttp_sequence or MITRE_TTP.get(req.name) or []
    if not ttp_sequence:
        raise HTTPException(status_code=400, detail="No TTP sequence provided or found for campaign name.")
    thread = threading.Thread(target=run_campaign_async, args=(req.name, ttp_sequence))
    thread.start()
    return {"status": "started", "campaign": req.name}

@app.get("/campaign_status/{name}")
def campaign_status(name: str):
    if name in campaign_results:
        return {"status": "completed", "evidence": campaign_results[name]}
    return {"status": "running or not found"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8081)
