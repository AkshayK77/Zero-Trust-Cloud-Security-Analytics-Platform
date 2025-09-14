# Zero-Trust AI Security Platform

A cloud-native, AI-powered, and fully observable security platform for modern organizations. This project combines zero-trust access control, ML-driven anomaly detection, autonomous purple teaming, and advanced analytics into a single, extensible system.

---

## 🚀 Project Overview
- **Zero Trust Architecture:** Policy-as-code, just-in-time access, RBAC, and session management.
- **AI/ML Threat Detection:** Real anomaly detection using a trained model on live telemetry.
- **Autonomous Purple Team:** Simulate adversary campaigns, collect evidence, and analyze TTPs.
- **RBAC & User Management:** Sign up, login, and role-based access for admin, analyst, and guest users.
- **Observability:** Integrated with OpenTelemetry, Jaeger (tracing), Prometheus, and Grafana (metrics).
- **Beautiful Dashboard:** Streamlit UI for analytics, admin controls, and live security insights.

---

## 🏗️ Architecture Summary
- **Kubernetes-native:** All services run as pods, managed by manifests and Terraform.
- **Core Services:**
  - `ml-threat-detection`: ML-powered anomaly detection (Isolation Forest, real model)
  - `purple-team`: Adversary simulation, campaign analytics, MITRE ATT&CK mapping
  - `zero-trust-policy`: RBAC, policy enforcement, session management, sign up/login
- **Observability:**
  - OpenTelemetry Collector for unified telemetry
  - Jaeger for distributed tracing
  - Prometheus for metrics
  - Grafana for dashboards (optional, see below)
- **Dashboard:** Streamlit app for all analytics, admin, and user actions

---

## 🌟 Features & Extensibility
- **ML anomaly detection** on real telemetry (customizable model and features)
- **Purple team automation** with campaign evidence and TTP analytics
- **RBAC with sign up/login** and privilege management (admin can revoke)
- **Live analytics:** Anomalies, campaign runs, session charts, and more
- **Jaeger & Prometheus integration** for full observability (optional)
- **Easy to extend:** Add new users, policies, detection rules, or dashboards

---

## ⚡ Quick Start Guide

### 1. **Clone the Repo & Install Requirements**
```sh
git clone <your-repo-url>
cd zero-trust-ai-hunting
pip install -r requirements_ml.txt
```

### 2. **Train the ML Model (One-Time)**
```sh
python train_anomaly_model.py
```

### 3. **Start Everything with One Command**
```sh
python run_platform.py
```
- This will start Docker Desktop, KIND, apply manifests, start all port-forwards (including Grafana and Jaeger), and launch the Streamlit dashboard.

### 4. **Access the Dashboards & UIs**
- **Streamlit Security Dashboard:** [http://localhost:8501](http://localhost:8501)
- **Grafana (metrics):** [http://localhost:3000](http://localhost:3000) (default login: admin/admin)
- **Jaeger (traces):** [http://localhost:16686](http://localhost:16686)

---

## 🖥️ How to Use the Platform

### **Sign Up & Login**
- Choose a role (admin, analyst, guest) and sign up or log in.
- Admins have full privileges; analysts can view analytics; guests have limited access.

### **Security Analytics Dashboard**
- **Anomaly Detection:** View detected anomalies over time and recent anomalous events.
- **Purple Team:** Run campaigns, view evidence, and analyze TTP frequency.
- **Session Management:** Request access, view active sessions, and (as admin) revoke privileges.
- **Trace Analytics:** See recent traces and link to Jaeger for full details.
- **(Admin/Analyst) Advanced Analytics:** Session and campaign charts, all in a professional UI.

### **ML & Telemetry**
- The platform uses a real trained model (`anomaly_model.joblib`) for anomaly detection.
- Send telemetry events to `/ingest` (see dashboard or use provided scripts).
- Anomalies are detected and visualized live.

### **Purple Team Automation**
- Run adversary campaigns mapped to MITRE ATT&CK.
- View campaign results, evidence, and analytics in the dashboard.

### **RBAC & Policy Management**
- Sign up/login with different roles.
- Admins can revoke privileges for non-admin users.
- Policies are managed via `policy_bundle.yaml` (easy to extend).

### **Observability**
- All services are instrumented with OpenTelemetry for traces and metrics.
- Jaeger UI shows distributed traces for debugging and performance analysis.
- Prometheus scrapes metrics from the otel-collector.
- Grafana can be used for advanced system dashboards (see below).

---

## 📊 Grafana, Prometheus, and Jaeger Integration
- **Grafana coupling is possible and recommended for production.**
- The platform is fully instrumented for Prometheus/Grafana/Jaeger.
- For this demo, the focus is on the built-in Streamlit dashboard, but you can:
  - Access Grafana at [http://localhost:3000](http://localhost:3000) (default admin/admin)
  - Access Jaeger at [http://localhost:16686](http://localhost:16686)
  - Add Prometheus as a data source in Grafana (URL: `http://prometheus:9090` in-cluster, or `http://localhost:9090` if port-forwarded)
  - Create dashboards for any metric, trace, or SLO you care about

---

## 🛠️ How to Add Users, Policies, or Extend the Platform
- **Add users:** Use the sign up form in the dashboard, or add to the USERS dict in `zero_trust_policy_service.py`.
- **Add policies:** Edit `policy_bundle.yaml` to define new resources, allowed roles, and durations.
- **Add detection rules:** Update the ML model and retrain with new features or data.
- **Add analytics:** Extend the Streamlit dashboard with new charts, tables, or controls.
- **Integrate with more data sources:** Add new telemetry receivers or exporters in the otel-collector config.

---

## 📝 Notes & Recommendations
- **Production use:** For real deployments, use persistent storage for users/policies, secure secrets, and enable TLS.
- **Cloud deployment:** The platform is ready for EKS, GKE, AKS, or any managed Kubernetes.
- **CI/CD:** Integrate with GitHub Actions or your favorite CI/CD tool for automated builds and tests.
- **Security:** Harden RBAC, use real authentication, and monitor for threats using the built-in analytics.

---

## 🙌 Demo, Research, and Growth
- This platform is ready for demos, research, and as a foundation for enterprise security products.
- Easily extend with new ML models, detection logic, or integrations.
- Showcases best practices in cloud-native security, observability, and automation.

---

**Enjoy your Zero-Trust AI Security Platform!**
