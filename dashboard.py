import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Zero-Trust AI Security Dashboard", layout="wide")
st.title("Zero-Trust AI Security Platform Dashboard")

# --- Helper to get roles dynamically from API (simulate USERS dict) ---
def get_roles_from_api():
    return ["admin", "analyst", "guest"]

# --- Session State ---
if "selected_role" not in st.session_state:
    st.session_state.selected_role = None
if "jwt_token" not in st.session_state:
    st.session_state.jwt_token = None
if "username" not in st.session_state:
    st.session_state.username = None
if "login_success" not in st.session_state:
    st.session_state.login_success = False
if "show_signup" not in st.session_state:
    st.session_state.show_signup = False

# --- Landing Page: Role Selection or Sign Up ---
if not st.session_state.selected_role and not st.session_state.jwt_token and not st.session_state.show_signup:
    st.header("Select Your Role")
    roles = get_roles_from_api()
    cols = st.columns(len(roles))
    for i, role in enumerate(roles):
        if cols[i].button(role.capitalize()):
            st.session_state.selected_role = role
    st.markdown("---")
    if st.button("Sign Up"):
        st.session_state.show_signup = True
    st.stop()

# --- Sign Up Form ---
if st.session_state.show_signup:
    st.header("Sign Up for Zero Trust Policy Service")
    with st.form("signup_form"):
        new_username = st.text_input("Choose a Username", value="")
        new_password = st.text_input("Choose a Password", type="password", value="")
        new_role = st.selectbox("Select Role", get_roles_from_api())
        signup_btn = st.form_submit_button("Sign Up")
        if signup_btn:
            try:
                resp = requests.post(
                    "http://localhost:8082/signup",
                    json={"username": new_username, "password": new_password, "role": new_role}
                )
                if resp.status_code == 200:
                    st.success(f"Sign up successful! Please log in as {new_username}.")
                    st.session_state.show_signup = False
                else:
                    st.error(f"Sign up failed: {resp.json().get('detail', resp.text)}")
            except Exception as e:
                st.error(f"Sign up error: {e}")
    if st.button("Back to Login"):
        st.session_state.show_signup = False
    st.stop()

# --- Login Form for Selected Role ---
if st.session_state.selected_role and not st.session_state.jwt_token:
    st.header(f"Login as {st.session_state.selected_role.capitalize()}")
    with st.form("login_form"):
        username = st.text_input("Username", value="")
        password = st.text_input("Password", type="password", value="")
        login_btn = st.form_submit_button("Login")
        if login_btn:
            try:
                resp = requests.post(
                    "http://localhost:8082/login",
                    data={"username": username, "password": password},
                    headers={"Content-Type": "application/x-www-form-urlencoded"}
                )
                if resp.status_code == 200:
                    st.session_state.jwt_token = resp.json()["access_token"]
                    st.session_state.username = username
                    st.session_state.login_success = True
                    st.success(f"Logged in as {username} ({st.session_state.selected_role})")
                else:
                    st.session_state.jwt_token = None
                    st.session_state.username = None
                    st.session_state.login_success = False
                    st.error(f"Login failed: {resp.json().get('detail', resp.text)}")
            except Exception as e:
                st.error(f"Login error: {e}")
    if st.button("Back to Role Selection"):
        st.session_state.selected_role = None
    st.stop()

# --- Main Dashboard (after login) ---
st.sidebar.success(f"Authenticated as {st.session_state.username} ({st.session_state.selected_role})")

# --- Campaign Analytics (admin/analyst only) ---
if st.session_state.selected_role in ["admin", "analyst"]:
    with st.expander("📊 Campaign Analytics", expanded=True):
        campaign_names = ["Initial Access", "Lateral Movement", "Privilege Escalation", "Exfiltration"]
        campaign_counts = {}
        ttp_counts = {}
        for name in campaign_names:
            try:
                resp = requests.get(f"http://localhost:8081/campaign_status/{name.replace(' ', '%20')}")
                data = resp.json()
                if data.get("status") == "completed":
                    campaign_counts[name] = campaign_counts.get(name, 0) + 1
                    for ev in data.get("evidence", []):
                        ttp = ev.get("ttp")
                        ttp_counts[ttp] = ttp_counts.get(ttp, 0) + 1
            except Exception:
                pass
        st.markdown(":rainbow[Campaign Runs by Type]")
        if campaign_counts:
            st.bar_chart(pd.Series(campaign_counts))
        st.markdown(":rainbow[TTP Frequency Across Campaigns]")
        if ttp_counts:
            st.bar_chart(pd.Series(ttp_counts))
        st.caption("These charts help you visualize purple team activity and adversary simulation coverage.")
    st.markdown("---")

# --- Campaign Options ---
campaign_options = ["Initial Access", "Lateral Movement", "Privilege Escalation", "Exfiltration"]

st.header("Purple Team Campaign Results")
campaign = st.selectbox("Select Campaign Name", campaign_options, index=1)
col1, col2 = st.columns(2)
with col1:
    if st.button("Run Campaign"):
        try:
            resp = requests.post(
                "http://localhost:8081/run_campaign",
                json={"name": campaign}
            )
            st.success(f"Run Campaign Response: {resp.json()}")
        except Exception as e:
            st.error(f"Error running campaign: {e}")
with col2:
    if st.button("Check Campaign Status"):
        try:
            resp = requests.get(f"http://localhost:8081/campaign_status/{campaign.replace(' ', '%20')}")
            st.subheader("Status:")
            st.write(resp.json().get("status", "No status returned"))
            st.subheader("Evidence:")
            st.json(resp.json().get("evidence", {}))
        except Exception as e:
            st.error(f"Error fetching campaign status: {e}")

# --- Zero Trust Policy Actions (RBAC Protected) ---
st.header("Zero Trust Policy Actions (RBAC Protected)")
if st.session_state.jwt_token:
    with st.form("request_access_form"):
        resource = st.text_input("Resource", value="db-prod")
        role = st.text_input("Role", value=st.session_state.selected_role)
        reason = st.text_input("Reason", value="incident response")
        submit_access = st.form_submit_button("Request Access")
        if submit_access:
            try:
                resp = requests.post(
                    "http://localhost:8082/request_access",
                    json={"user": st.session_state.username, "role": role, "resource": resource, "reason": reason},
                    headers={"Authorization": f"Bearer {st.session_state.jwt_token}"}
                )
                if resp.status_code == 200:
                    st.success(f"Access granted: {resp.json()}")
                else:
                    st.error(f"Access denied: {resp.json().get('detail', resp.text)}")
            except Exception as e:
                st.error(f"Error requesting access: {e}")
    st.subheader("Active Sessions")
    try:
        resp = requests.get(
            "http://localhost:8082/policy_status",
            headers={"Authorization": f"Bearer {st.session_state.jwt_token}"}
        )
        sessions = resp.json().get("active_sessions", [])
        st.json(resp.json())
        # --- Analysis Visuals (admin/analyst only) ---
        if st.session_state.selected_role in ["admin", "analyst"] and sessions:
            df = pd.DataFrame(sessions)
            with st.expander("📈 Session Analytics", expanded=True):
                st.markdown(":blue[Active Sessions by Role]")
                st.bar_chart(df["role"].value_counts())
                st.markdown(":blue[Resource Access Frequency]")
                st.bar_chart(df["resource"].value_counts())
                st.caption("These charts help you visualize access patterns and privilege usage.")
        # --- Admin: Revoke Privileges ---
        if st.session_state.selected_role == "admin" and sessions:
            st.markdown("---")
            st.subheader(":red[Revoke Privileges]")
            # Only show sessions for non-admin roles
            non_admin_sessions = [s for s in sessions if s["role"] != "admin"]
            if not non_admin_sessions:
                st.info("No non-admin sessions to revoke.")
            for i, session in enumerate(non_admin_sessions):
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.write(f"User: {session['user']} | Role: {session['role']} | Resource: {session['resource']} | Expires: {session['expiry']}")
                with col2:
                    if st.button(f"Revoke", key=f"revoke_{i}"):
                        try:
                            revoke_resp = requests.post(
                                f"http://localhost:8082/revoke_access/{session['session_id']}",
                                headers={"Authorization": f"Bearer {st.session_state.jwt_token}"}
                            )
                            if revoke_resp.status_code == 200:
                                st.success(f"Revoked session for {session['user']} on {session['resource']}")
                            else:
                                st.error(f"Failed to revoke: {revoke_resp.json().get('detail', revoke_resp.text)}")
                        except Exception as e:
                            st.error(f"Error revoking session: {e}")
    except Exception as e:
        st.error(f"Error fetching policy status: {e}")
else:
    st.info("Please log in to request access or view policy status.")

# --- Detection Service Health ---
st.header("Detection Service Health")
try:
    resp = requests.get("http://localhost:8080/health")
    st.write(resp.json())
except Exception as e:
    st.error(f"Detection service not reachable: {e}")

# --- Zero Trust Policy Health ---
st.header("Zero Trust Policy Health")
try:
    resp = requests.get("http://localhost:8082/health")
    st.write(resp.json())
except Exception as e:
    st.error(f"Zero trust policy service not reachable: {e}")

# --- Anomaly Analytics (admin/analyst only) ---
if st.session_state.selected_role in ["admin", "analyst"]:
    try:
        resp = requests.get("http://localhost:8080/anomalies")
        anomalies = resp.json().get("anomalies", [])
        if anomalies:
            import pandas as pd
            import datetime
            df_anom = pd.DataFrame(anomalies)
            df_anom["datetime"] = df_anom["timestamp"].apply(lambda ts: datetime.datetime.fromtimestamp(ts))
            df_anom = df_anom.sort_values("datetime")
            st.subheader("Detected Anomalies Over Time")
            st.line_chart(df_anom.set_index("datetime").resample('1T').size())
            st.write("Recent Anomalies:")
            st.dataframe(df_anom[["datetime", "event"]].tail(10), use_container_width=True)
        else:
            st.info("No anomalies detected yet.")
    except Exception as e:
        st.error(f"Error fetching anomaly data: {e}")

# --- Jaeger Trace Visualization (admin/analyst only) ---
if st.session_state.selected_role in ["admin", "analyst"]:
    import requests
    import pandas as pd
    import datetime
    st.subheader("Recent Traces (Jaeger)")
    try:
        # Query Jaeger API for recent traces (using the Jaeger query service REST API)
        jaeger_api = "http://localhost:16686/api/traces?limit=10&lookback=1h"
        resp = requests.get(jaeger_api)
        traces = resp.json().get("data", [])
        if traces:
            trace_rows = []
            for t in traces:
                trace_id = t.get("traceID")
                start_time = min([span["startTime"] for span in t.get("spans", [])])
                duration = sum([span["duration"] for span in t.get("spans", [])]) / 1e6  # ms
                services = list(set([span["processID"] for span in t.get("spans", [])]))
                trace_rows.append({
                    "Trace ID": trace_id,
                    "Start Time": datetime.datetime.fromtimestamp(int(start_time) / 1e6),
                    "Duration (ms)": duration,
                    "Services": ", ".join(services),
                    "Link": f"http://localhost:16686/trace/{trace_id}"
                })
            df_traces = pd.DataFrame(trace_rows)
            st.dataframe(df_traces[["Start Time", "Duration (ms)", "Services", "Link"]], use_container_width=True)
        else:
            st.info("No recent traces found in Jaeger.")
    except Exception as e:
        st.error(f"Error fetching traces from Jaeger: {e}")
