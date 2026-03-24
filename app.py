import streamlit as st
import requests
import pandas as pd

API_BASE = "http://127.0.0.1:8000"

st.set_page_config(page_title="Churn Dashboard", layout="wide")

st.markdown("""
<style>
    .stApp { background: #f5f6fa; }
    .block-container { padding-top: 1.5rem; max-width: 1100px; }
    div[data-testid="metric-container"] {
        background: white;
        border: 1px solid #e2e4ea;
        border-radius: 10px;
        padding: 14px 18px;
    }
    h1 { font-size: 1.6rem !important; }
    h2 { font-size: 1.1rem !important; color: #555 !important; }
</style>
""", unsafe_allow_html=True)


# ── API helpers ───────────────────────────────
def api_get(path):
    try:
        r = requests.get(f"{API_BASE}{path}", timeout=5)
        r.raise_for_status()
        return r.json(), None
    except requests.exceptions.ConnectionError:
        return None, "⚠️ Cannot connect to API. Make sure the FastAPI server is running."
    except Exception as e:
        return None, str(e)

def api_post(path, payload):
    try:
        r = requests.post(f"{API_BASE}{path}", json=payload, timeout=5)
        r.raise_for_status()
        return r.json(), None
    except requests.exceptions.ConnectionError:
        return None, "⚠️ Cannot connect to API. Make sure the FastAPI server is running."
    except Exception as e:
        return None, str(e)

def api_put(path, payload):
    try:
        r = requests.put(f"{API_BASE}{path}", json=payload, timeout=5)
        r.raise_for_status()
        return r.json(), None
    except requests.exceptions.ConnectionError:
        return None, "⚠️ Cannot connect to API. Make sure the FastAPI server is running."
    except Exception as e:
        return None, str(e)


# ── Sidebar ───────────────────────────────────
st.sidebar.title("📊 Churn App")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "All Customers", "Customer Detail", "Add Customer", "Update & Predict"],
    label_visibility="collapsed"
)
st.sidebar.markdown("---")
st.sidebar.caption(f"API: `{API_BASE}`")


# ─────────────────────────────────────────────
# DASHBOARD  →  GET /dashboard
# ─────────────────────────────────────────────
if page == "Dashboard":
    st.title("Dashboard")
    data, err = api_get("/dashboard")

    if err:
        st.error(err)
    elif data:
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Customers",       data.get("customers", 0))
        c2.metric("Predictions",     data.get("predictions", 0))
        c3.metric("Churned",         data.get("churn_yes", 0))
        c4.metric("Retained",        data.get("churn_no", 0))
        c5.metric("Churn Rate",      f"{data.get('percentage_of_churn', 0):.1%}")

        st.markdown("---")
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Avg Monthly Charges")
            st.metric("Average", f"${data.get('average_monthly_charges', 0):.2f}")
            st.markdown(" ")
            st.subheader("Churn vs Retained")
            chart_df = pd.DataFrame({
                "Status":    ["Retained", "Churned"],
                "Customers": [data.get("churn_no", 0), data.get("churn_yes", 0)]
            })
            st.bar_chart(chart_df, x="Status", y="Customers")

        with col2:
            st.subheader("🔴 High-Risk Customers (prob ≥ 65%)")
            # high_risk_customers → list of Prediction: customer_id, prediction, probability
            high_risk = data.get("high_risk_customers", [])
            if high_risk:
                for hr in high_risk:
                    prob = float(hr.get("probability", 0))
                    cid  = hr.get("customer_id", "—")
                    st.markdown(f"**Customer #{cid}** — {prob:.0%} churn probability")
                    st.progress(prob)
            else:
                st.info("No high-risk customers found.")


# ─────────────────────────────────────────────
# ALL CUSTOMERS  →  GET /get_customers
# Returns: { customers: [Customer], predictions: [Prediction] }
# Customer columns: id, gender, SeniorCitizen, tenure,
#                   MonthlyCharges, Contract, created_at, updated_at
# Prediction columns: id, customer_id, prediction, probability, timestamp
# ─────────────────────────────────────────────
elif page == "All Customers":
    st.title("All Customers")
    data, err = api_get("/get_customers")

    if err:
        st.error(err)
    elif data:
        customers   = data.get("customers", [])
        predictions = data.get("predictions", [])
        pred_map    = {p.get("customer_id"): p for p in predictions}

        if not customers:
            st.info("No customers in the database yet.")
        else:
            rows = []
            for c in customers:
                cid  = c.get("id")
                pred = pred_map.get(cid, {})
                rows.append({
                    "ID":           cid,
                    "Gender":       c.get("gender", "—"),
                    "Senior":       "Yes" if c.get("SeniorCitizen") else "No",
                    "Tenure (mo)":  c.get("tenure", "—"),
                    "Monthly ($)":  round(float(c.get("MonthlyCharges", 0)), 2),
                    "Contract":     c.get("Contract", "—"),
                    "Prediction":   pred.get("prediction", "—"),
                    "Probability":  f"{float(pred.get('probability', 0)):.0%}" if pred else "—",
                    "Predicted At": pred.get("timestamp", "—"),
                })

            df = pd.DataFrame(rows)

            col1, col2 = st.columns([2, 1])
            with col1:
                filter_pred = st.selectbox(
                    "Filter by Prediction",
                    ["All", "Yes (Churn)", "No (Retain)"]
                )
            with col2:
                st.metric("Total", len(df))

            if filter_pred == "Yes (Churn)":
                df = df[df["Prediction"] == "Yes"]
            elif filter_pred == "No (Retain)":
                df = df[df["Prediction"] == "No"]

            st.dataframe(df, use_container_width=True, hide_index=True)
            st.caption(f"Showing {len(df)} of {len(rows)} customers")


# ─────────────────────────────────────────────
# CUSTOMER DETAIL  →  GET /get_customer/{id}
# Returns: customer.raw_data (the CustomerCreate dict)
# raw_data keys (all lowercase from CustomerCreate schema):
#   gender, seniorcitizen, partner, dependents, tenure,
#   phoneservice, multiplelines, internetservice, onlinesecurity,
#   onlinebackup, deviceprotection, techsupport, streamingtv,
#   streamingmovies, contract, paperlessbilling, paymentmethod,
#   monthlycharges, totalcharges
# ─────────────────────────────────────────────
elif page == "Customer Detail":
    st.title("Customer Detail")
    cid = st.number_input("Customer ID", min_value=1, step=1, value=1)

    if st.button("Look Up"):
        raw, err = api_get(f"/get_customer/{int(cid)}")
        if err:
            st.error(err)
        elif raw:
            st.success(f"Customer #{cid}")
            col1, col2 = st.columns(2)
            items = list(raw.items())
            mid   = len(items) // 2
            with col1:
                for k, v in items[:mid]:
                    st.markdown(f"**{k}**: {v}")
            with col2:
                for k, v in items[mid:]:
                    st.markdown(f"**{k}**: {v}")
        else:
            st.warning("Customer not found.")


# ─────────────────────────────────────────────
# ADD CUSTOMER  →  POST /user_input
# Accepts: CustomerCreate (all lowercase fields)
# Returns: message, prediction ("Yes"/"No"), probability (float)
# Also saves customer + prediction to DB
# ─────────────────────────────────────────────
elif page == "Add Customer":
    st.title("Add New Customer")
    st.caption("Fills all fields, saves to database, and runs churn prediction.")

    with st.form("add_form"):
        st.subheader("Demographics")
        c1, c2, c3 = st.columns(3)
        with c1:
            gender     = st.selectbox("Gender", ["Male", "Female"])
            senior     = st.selectbox("Senior Citizen", [0, 1], format_func=lambda x: "Yes" if x else "No")
            partner    = st.selectbox("Partner", ["Yes", "No"])
            dependents = st.selectbox("Dependents", ["Yes", "No"])
        with c2:
            tenure         = st.number_input("Tenure (months)", min_value=0, max_value=120, value=12)
            monthlycharges = st.number_input("Monthly Charges ($)", min_value=0.0, max_value=500.0, value=50.0, step=0.01)
            totalcharges   = st.number_input("Total Charges ($)", min_value=0.0, value=600.0, step=0.01)
        with c3:
            contract       = st.selectbox("Contract", ["Month-to-month", "One year", "Two year"])
            paperlessbilling = st.selectbox("Paperless Billing", ["Yes", "No"])
            paymentmethod  = st.selectbox("Payment Method", [
                "Electronic check", "Mailed check",
                "Bank transfer (automatic)", "Credit card (automatic)"
            ])

        st.subheader("Services")
        s1, s2, s3 = st.columns(3)
        with s1:
            phoneservice   = st.selectbox("Phone Service", ["Yes", "No"])
            multiplelines  = st.selectbox("Multiple Lines", ["Yes", "No", "No phone service"])
        with s2:
            internetservice  = st.selectbox("Internet Service", ["DSL", "Fiber optic", "No"])
            onlinesecurity   = st.selectbox("Online Security", ["Yes", "No", "No internet service"])
            onlinebackup     = st.selectbox("Online Backup", ["Yes", "No", "No internet service"])
        with s3:
            deviceprotection = st.selectbox("Device Protection", ["Yes", "No", "No internet service"])
            techsupport      = st.selectbox("Tech Support", ["Yes", "No", "No internet service"])
            streamingtv      = st.selectbox("Streaming TV", ["Yes", "No", "No internet service"])
            streamingmovies  = st.selectbox("Streaming Movies", ["Yes", "No", "No internet service"])

        submitted = st.form_submit_button("➕ Add & Predict", use_container_width=True)

    if submitted:
        payload = {
            "gender":           gender,
            "seniorcitizen":    senior,
            "partner":          partner,
            "dependents":       dependents,
            "tenure":           tenure,
            "phoneservice":     phoneservice,
            "multiplelines":    multiplelines,
            "internetservice":  internetservice,
            "onlinesecurity":   onlinesecurity,
            "onlinebackup":     onlinebackup,
            "deviceprotection": deviceprotection,
            "techsupport":      techsupport,
            "streamingtv":      streamingtv,
            "streamingmovies":  streamingmovies,
            "contract":         contract,
            "paperlessbilling": paperlessbilling,
            "paymentmethod":    paymentmethod,
            "monthlycharges":   monthlycharges,
            "totalcharges":     totalcharges,
        }
        result, err = api_post("/user_input", payload)
        if err:
            st.error(err)
        elif result:
            st.markdown("---")
            prediction  = str(result.get("prediction", "—"))
            probability = float(result.get("probability", 0))

            col1, col2 = st.columns(2)
            with col1:
                if prediction == "Yes":
                    st.error("🔴 Churn Predicted")
                else:
                    st.success("🟢 No Churn")
                st.metric("Probability", f"{probability:.1%}")
                st.progress(probability)
            with col2:
                st.success(result.get("message", "Customer added successfully."))


# ─────────────────────────────────────────────
# UPDATE & PREDICT  →  PUT /update_and_predict/{id}
# Accepts: CustomerUpdate (SeniorCitizen, tenure, MonthlyCharges, totalcharges)
# Returns: message, customer (raw_data), prediction, probability
# ─────────────────────────────────────────────
elif page == "Update & Predict":
    st.title("Update & Predict")
    st.caption("Load an existing customer, edit their details, and re-run the churn model.")

    cid = st.number_input("Customer ID", min_value=1, step=1, value=1)

    if st.button("Load Customer"):
        raw, err = api_get(f"/get_customer/{int(cid)}")
        if err:
            st.error(err)
        elif raw:
            st.session_state["prefill"]    = raw
            st.session_state["prefill_id"] = int(cid)
            st.success(f"Loaded Customer #{cid} — edit below and submit.")
        else:
            st.warning("Customer not found.")

    prefill = st.session_state.get("prefill", {})

    st.markdown("---")
    # CustomerUpdate only accepts these 4 fields
    with st.form("update_form"):
        st.caption("Only these 4 fields can be updated (CustomerUpdate schema).")
        c1, c2 = st.columns(2)
        with c1:
            senior = st.selectbox(
                "Senior Citizen", [0, 1],
                index=int(prefill.get("seniorcitizen", 0)),
                format_func=lambda x: "Yes" if x else "No"
            )
            tenure = st.number_input(
                "Tenure (months)", min_value=0, max_value=120,
                value=int(prefill.get("tenure", 0))
            )
        with c2:
            monthly = st.number_input(
                "Monthly Charges ($)", min_value=0.0, max_value=500.0,
                value=float(prefill.get("monthlycharges", 0.0)), step=0.01
            )
            total = st.number_input(
                "Total Charges ($)", min_value=0.0,
                value=float(prefill.get("totalcharges", 0.0)), step=0.01
            )

        submitted = st.form_submit_button("💾 Update & Predict", use_container_width=True)

    if submitted:
        target_id = st.session_state.get("prefill_id", int(cid))
        result, err = api_put(f"/update_and_predict/{target_id}", {
            "SeniorCitizen":  senior,
            "tenure":         tenure,
            "MonthlyCharges": monthly,
            "totalcharges":   total,
        })
        if err:
            st.error(err)
        elif result:
            if "error" in result:
                st.error(result["error"])
            else:
                prediction  = str(result.get("prediction", "—"))
                probability = float(result.get("probability", 0))

                st.markdown("---")
                col1, col2 = st.columns(2)
                with col1:
                    if prediction == "Yes":
                        st.error("🔴 Churn Predicted")
                    else:
                        st.success("🟢 No Churn")
                    st.metric("Churn Probability", f"{probability:.1%}")
                    st.progress(probability)
                with col2:
                    st.success(result.get("message", "Updated successfully."))
                    updated = result.get("customer", {})
                    if updated:
                        st.markdown("**Updated values:**")
                        for k in ["seniorcitizen", "tenure", "monthlycharges", "totalcharges"]:
                            if k in updated:
                                st.write(f"- **{k}**: {updated[k]}")