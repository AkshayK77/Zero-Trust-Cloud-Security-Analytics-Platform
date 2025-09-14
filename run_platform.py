import subprocess
import time
import os
import sys
import signal

# --- CONFIG ---
DOCKER_DESKTOP_PATH = r"C:\Program Files\Docker\Docker\Docker Desktop.exe"
KIND_CONTAINER_NAME = "zt-dev-control-plane"
NAMESPACE = "security-platform"
OBS_NAMESPACE = "observability"
MANIFESTS = [
    "ml_threat_detection_deployment.yaml",
    "purple_team_deployment.yaml",
    "zero_trust_deployment.yaml"
]
PORT_FORWARDS = [
    ("svc/ml-threat-detection", 8080, NAMESPACE),
    ("svc/purple-team", 8081, NAMESPACE),
    ("svc/zero-trust-policy", 8082, NAMESPACE),
    ("svc/grafana", 3000, OBS_NAMESPACE),
    ("svc/jaeger-query", 16686, OBS_NAMESPACE)
]

# --- HELPERS ---
def is_docker_running():
    try:
        result = subprocess.run(["docker", "info"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return result.returncode == 0
    except Exception:
        return False

def start_docker_desktop():
    print("[INFO] Starting Docker Desktop...")
    subprocess.Popen([DOCKER_DESKTOP_PATH])
    # Wait for Docker to be ready
    for _ in range(60):
        if is_docker_running():
            print("[INFO] Docker Desktop is running.")
            return
        time.sleep(2)
    print("[ERROR] Docker Desktop did not start in time.")
    sys.exit(1)

def is_kind_running():
    try:
        result = subprocess.run(["docker", "inspect", "-f", "{{.State.Running}}", KIND_CONTAINER_NAME], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return b'true' in result.stdout
    except Exception:
        return False

def start_kind():
    print(f"[INFO] Starting KIND cluster ({KIND_CONTAINER_NAME})...")
    subprocess.run(["docker", "start", KIND_CONTAINER_NAME])
    # Wait for K8s API to be ready
    for _ in range(60):
        result = subprocess.run(["kubectl", "get", "nodes"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if b'Ready' in result.stdout:
            print("[INFO] KIND cluster is running.")
            return
        time.sleep(2)
    print("[ERROR] KIND cluster did not start in time.")
    sys.exit(1)

def are_services_running():
    try:
        result = subprocess.run(["kubectl", "get", "pods", "-n", NAMESPACE], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        output = result.stdout.decode()
        return all(svc in output and 'Running' in output for svc in ['ml-threat-detection', 'purple-team', 'zero-trust-policy'])
    except Exception:
        return False

def apply_manifests():
    print("[INFO] Applying Kubernetes manifests...")
    for manifest in MANIFESTS:
        subprocess.run(["kubectl", "apply", "-f", manifest])
    # Wait for pods to be running
    for _ in range(60):
        if are_services_running():
            print("[INFO] All services are running.")
            return
        time.sleep(2)
    print("[ERROR] Services did not start in time.")
    sys.exit(1)

def start_port_forward(resource, port, namespace):
    return subprocess.Popen([
        "kubectl", "port-forward", "-n", namespace, resource, f"{port}:{port if port != 8080 and port != 8081 and port != 8082 else 80}"
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def main():
    print("[INFO] Zero-Trust AI Platform Launcher")
    # 1. Start Docker Desktop if needed
    if not is_docker_running():
        start_docker_desktop()
    else:
        print("[INFO] Docker Desktop already running.")
    # 2. Start KIND if needed
    if not is_kind_running():
        start_kind()
    else:
        print("[INFO] KIND cluster already running.")
    # 3. Apply manifests if services not running
    if not are_services_running():
        apply_manifests()
    else:
        print("[INFO] All services already running.")
    # 4. Start port-forwards
    print("[INFO] Starting port-forwards (including Grafana and Jaeger)...")
    port_forward_procs = [start_port_forward(res, port, ns) for res, port, ns in PORT_FORWARDS]
    time.sleep(3)
    # 5. Start Streamlit dashboard
    print("[INFO] Launching Streamlit dashboard...")
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "dashboard.py"])
    finally:
        print("[INFO] Cleaning up port-forwards...")
        for proc in port_forward_procs:
            proc.terminate()
        print("[INFO] Done.")

if __name__ == "__main__":
    main()
