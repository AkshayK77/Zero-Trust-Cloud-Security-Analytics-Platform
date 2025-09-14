from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Dict, Any, List
import logging
import uvicorn
import threading
import time
import uuid
import yaml
import jwt
from datetime import datetime, timedelta

# --- CONFIGURATION ---
SECRET_KEY = "supersecretkey"  # In production, use a secure env var
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# --- USER & ROLE MANAGEMENT ---
# Demo user store: username -> {password, roles}
USERS = {
    "alice": {"password": "password123", "roles": ["admin"]},
    "bob": {"password": "hunter2", "roles": ["analyst"]},
    "eve": {"password": "guestpass", "roles": ["guest"]},
}

AVAILABLE_ROLES = ["admin", "analyst", "guest"]

# --- LOGGING ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ZeroTrustPolicyService")

app = FastAPI(title="Zero Trust Policy Service with RBAC")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# --- IN-MEMORY SESSION STORE ---
active_sessions: Dict[str, Dict[str, Any]] = {}

# --- POLICY LOADING ---
class Policy(BaseModel):
    resource: str
    allowed_roles: List[str]
    max_duration: int  # seconds

def load_policies(path="policy_bundle.yaml") -> List[Policy]:
    try:
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
        return [Policy(**p) for p in data.get('policies', [])]
    except Exception as e:
        logger.warning(f"Could not load policies: {e}")
        return []

policies = load_policies()

# --- AUTHENTICATION & RBAC HELPERS ---
def authenticate_user(username: str, password: str):
    user = USERS.get(username)
    if user and user["password"] == password:
        return {"username": username, "roles": user["roles"]}
    return None

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        roles: List[str] = payload.get("roles", [])
        if username is None or roles is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"username": username, "roles": roles}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

def require_role(required_role: str):
    def role_checker(user=Depends(get_current_user)):
        if required_role not in user["roles"]:
            raise HTTPException(status_code=403, detail="Forbidden: insufficient role")
        return user
    return role_checker

# --- API MODELS ---
class AccessRequest(BaseModel):
    user: str
    role: str
    resource: str
    reason: str = ""

class SignupRequest(BaseModel):
    username: str
    password: str
    role: str

# --- SIGNUP ENDPOINT ---
@app.post("/signup")
def signup(req: SignupRequest):
    if req.username in USERS:
        raise HTTPException(status_code=400, detail="Username already exists")
    if req.role not in AVAILABLE_ROLES:
        raise HTTPException(status_code=400, detail="Invalid role")
    USERS[req.username] = {"password": req.password, "roles": [req.role]}
    logger.info(f"New user registered: {req.username} as {req.role}")
    return {"status": "success", "message": f"User {req.username} registered as {req.role}"}

# --- AUTHENTICATION ENDPOINT ---
@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    access_token = create_access_token(
        data={"sub": user["username"], "roles": user["roles"]}
    )
    logger.info(f"User {user['username']} logged in with roles {user['roles']}")
    return {"access_token": access_token, "token_type": "bearer"}

# --- SECURE ENDPOINTS ---
@app.post("/request_access")
def request_access(req: AccessRequest, user=Depends(require_role("admin"))):
    """Only admins can request access for this demo."""
    for policy in policies:
        if req.resource == policy.resource and req.role in policy.allowed_roles:
            session_id = str(uuid.uuid4())
            expiry = time.time() + policy.max_duration
            active_sessions[session_id] = {
                "user": req.user,
                "role": req.role,
                "resource": req.resource,
                "reason": req.reason,
                "expiry": expiry
            }
            logger.info(f"Granted JIT access: {active_sessions[session_id]}")
            return {"session_id": session_id, "expires_at": expiry}
    logger.warning(f"Access denied for {req.user} to {req.resource} as {req.role}")
    raise HTTPException(status_code=403, detail="Access denied by policy")

@app.post("/revoke_access/{session_id}")
def revoke_access(session_id: str, user=Depends(require_role("admin"))):
    """Only admins can revoke access."""
    if session_id in active_sessions:
        session = active_sessions.pop(session_id)
        logger.info(f"Revoked session: {session}")
        return {"status": "revoked", "session": session}
    raise HTTPException(status_code=404, detail="Session not found")

@app.get("/policy_status")
def policy_status(user=Depends(get_current_user)):
    """Any authenticated user can check policy status."""
    now = time.time()
    valid_sessions = [s for s in active_sessions.values() if s['expiry'] > now]
    return {"active_sessions": valid_sessions, "policy_count": len(policies)}

@app.get("/health")
def health_check():
    return {"status": "ok"}

# --- BACKGROUND SESSION MONITOR ---
def session_monitor():
    while True:
        now = time.time()
        expired = [sid for sid, s in active_sessions.items() if s['expiry'] <= now]
        for sid in expired:
            session = active_sessions.pop(sid)
            logger.info(f"Auto-revoked expired session: {session}")
        time.sleep(5)

monitor_thread = threading.Thread(target=session_monitor, daemon=True)
monitor_thread.start()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8082)
