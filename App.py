from style import hero
import streamlit as st
import pandas as pd
import joblib

st.set_page_config(page_title="Network Intrusion Detector", page_icon="🛡️", layout="wide")

from auth import require_login
require_login()

# Load the trained model once
@st.cache_resource
def load_model():
    return joblib.load("model.pkl"), joblib.load("columns.pkl"), joblib.load("attack_model.pkl")

model, model_columns, attack_model = load_model()

# ---------- Header ----------
hero("🛡️ Network Intrusion Detection System",
     "Upload network traffic records to identify suspicious activity.")

# ---------- Sidebar: sensitivity ----------
st.sidebar.header("Settings")
level = st.sidebar.select_slider(
    "Detection sensitivity",
    options=["Low", "Balanced", "High"],
    value="Balanced",
)
thresholds = {"Low": 0.5, "Balanced": 0.3, "High": 0.1}
threshold = thresholds[level]
st.sidebar.write(f"Threshold: **{threshold}**")
st.sidebar.caption(
    "Higher sensitivity catches more attacks but raises more false alarms."
)

# ---------- Upload ----------
uploaded = st.file_uploader("Upload a CSV file of network traffic", type=["csv"])

if uploaded is not None:
    df = pd.read_csv(uploaded)

    # Check the file has the expected columns
    required = ["protocol_type", "service", "flag", "src_bytes", "dst_bytes"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        st.error(f"This file is missing required columns: {missing}")
        st.stop()

    # Keep the true label (if present) for checking results
    actual = df["label"] if "label" in df.columns else None

    # Prepare features the same way as in training
    features = df.drop(columns=[c for c in ["label", "difficulty", "target"] if c in df.columns])
    features = pd.get_dummies(features)
    features = features.reindex(columns=model_columns, fill_value=0)

    # Predict
    scores = model.predict_proba(features)[:, 1]
    df["suspicion_score"] = scores.round(3)
    df["prediction"] = ["Suspicious" if s >= threshold else "Normal" for s in scores]
    def severity(s):
        if s < threshold:
            return "None"
        if s >= 0.8:
            return "High"
        if s >= 0.5:
            return "Medium"
        return "Low"

    df["severity"] = [severity(s) for s in scores]

    df["attack_type"] = "-"
    flagged_mask = df["prediction"] == "Suspicious"
    if flagged_mask.any():
        df.loc[flagged_mask, "attack_type"] = attack_model.predict(features[flagged_mask])

    # ---------- Summary ----------
    total = len(df)
    n_susp = (df["prediction"] == "Suspicious").sum()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Records analyzed", total)
    c2.metric("Suspicious", n_susp)
    c3.metric("Suspicious share", f"{n_susp / total:.1%}")
    c4.metric("High severity", (df["severity"] == "High").sum())

    if n_susp > 0:
        st.warning(f"⚠️ {n_susp} suspicious records detected.")
    else:
        st.success("No suspicious activity detected.")

    # ---------- Charts ----------
    left, right = st.columns(2)
    with left:
        st.subheader("Normal vs. Suspicious")
        st.bar_chart(df["prediction"].value_counts())
    with right:
        st.subheader("Suspicious records by attack type")
        susp = df[df["prediction"] == "Suspicious"]
        if len(susp) > 0:
            st.bar_chart(susp["attack_type"].value_counts())
        else:
            st.write("Nothing to show.")

    # ---------- Accuracy check ----------
    if actual is not None:
        st.subheader("Performance on this file")
        is_attack = actual != "normal"
        flagged = df["prediction"] == "Suspicious"
        attacks = is_attack.sum()
        normals = (~is_attack).sum()
        detection = (flagged & is_attack).sum() / attacks if attacks else 0
        false_alarm = (flagged & ~is_attack).sum() / normals if normals else 0
        p1, p2 = st.columns(2)
        p1.metric("Detection rate", f"{detection:.1%}")
        p2.metric("False alarm rate", f"{false_alarm:.1%}")

    with st.expander("What do these attack types mean?"):
        st.write("**DoS:** floods a system with traffic so it stops responding.")
        st.write("**Probe:** scans the network to find open ports and weaknesses.")
        st.write("**R2L:** a remote attacker tries to gain access to a local machine.")
        st.write("**U2R:** a normal user tries to gain administrator rights.")
        
    with st.expander("What does the detector look at most?"):
        importance = pd.Series(model.feature_importances_, index=model_columns)
        st.bar_chart(importance.sort_values(ascending=False).head(10))
        st.caption("Top 10 features the detection model relies on overall.")
    # ---------- Results table ----------
    st.subheader("Results")
    only_susp = st.checkbox("Show only suspicious records")
    shown = df[df["prediction"] == "Suspicious"] if only_susp else df
    first = ["prediction", "attack_type", "severity", "suspicion_score"]
    shown = shown[first + [c for c in shown.columns if c not in first]]

    def highlight(row):
        colors = {"High": "#fecaca", "Medium": "#fed7aa", "Low": "#fef08a"}
        c = colors.get(row["severity"], "")
        style = f"background-color: {c}; color: black" if c else ""
        return [style] * len(row)

    st.dataframe(shown.head(1000).style.apply(highlight, axis=1), use_container_width=True)

    # ---------- Download ----------
    st.download_button(
        "Download results as CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name="detection_results.csv",
        mime="text/csv",
    )
else:
    st.info("Upload a CSV file to begin. Use sample_traffic.csv to try it out.")