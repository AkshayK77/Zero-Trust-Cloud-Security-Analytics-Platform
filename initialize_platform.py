import subprocess
import sys

def check_tool(tool):
    try:
        subprocess.run([tool, '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(f"{tool} is installed.")
    except Exception:
        print(f"{tool} is NOT installed or not in PATH.")
        sys.exit(1)

def check_k8s_access():
    try:
        subprocess.run(['kubectl', 'get', 'nodes'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print("Kubernetes cluster access verified.")
    except Exception:
        print("Cannot access Kubernetes cluster. Check your kubeconfig.")
        sys.exit(1)

def main():
    print("Checking required tools...")
    check_tool('terraform')
    check_tool('kubectl')
    print("\nVerifying Kubernetes access...")
    check_k8s_access()
    print("\nEnvironment initialization complete.")

if __name__ == "__main__":
    main()
