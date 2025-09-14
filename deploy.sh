#!/bin/bash
set -e

# Step 1: Initialize and apply Terraform
cd $(dirname "$0")
if [ -f infrastructure_main.tf ] || [ -f terraform_infrastructure.tf ]; then
  echo "Initializing Terraform..."
  terraform init
  echo "Applying Terraform..."
  terraform apply -auto-approve
else
  echo "No Terraform files found. Skipping infrastructure provisioning."
fi

# Step 2: Apply Kubernetes manifests
for manifest in ml_threat_detection_deployment.yaml purple_team_deployment.yaml zero_trust_deployment.yaml rbac_config.yaml security_falco_config.yaml telemetry_otel_config.yaml; do
  if [ -f "$manifest" ]; then
    echo "Applying $manifest..."
    kubectl apply -f "$manifest"
  fi
done

echo "Deployment complete."
