import streamlit as st
import pandas as pd
import joblib
import matplotlib.pyplot as plt

st.set_page_config(page_title="Model performance", page_icon="📊", layout="wide")

from auth import require_login
require_login()

st.title("📊 Model Performance")
st.write("Evaluation results on the NSL-KDD test set (KDDTest+).")

@st.cache_data
def load_eval():
    return joblib.load("evaluation.pkl")

ev = load_eval()

# ---------- 1. Model comparison ----------
st.subheader("1. Model comparison")
st.dataframe(ev["model_table"], use_container_width=True)
st.caption(
    "Random Forest at threshold 0.3 gave the best balance of accuracy, "
    "detection rate and false alarm rate."
)

# ---------- 2. ROC curve and confusion matrix ----------
left, right = st.columns(2)

with left:
    st.subheader("2. ROC curves")
    fig, ax = plt.subplots(figsize=(6, 5))
    for name, d in ev["roc"].items():
        ax.plot(d["fpr"], d["tpr"], label=f"{name} (AUC = {d['auc']:.3f})")
    ax.plot([0, 1], [0, 1], "k--", label="Random guess")
    ax.set_xlabel("False alarm rate")
    ax.set_ylabel("Detection rate")
    ax.legend(loc="lower right")
    st.pyplot(fig)
    st.caption("Curves closer to the top-left corner are better.")

with right:
    st.subheader("3. Detector confusion matrix")
    cm = pd.DataFrame(
        ev["detector_cm"],
        index=["actual Normal", "actual Attack"],
        columns=["predicted Normal", "predicted Attack"],
    )
    st.dataframe(cm.style.background_gradient(cmap="Blues"), use_container_width=True)
    st.caption("Random Forest, threshold 0.3.")

# ---------- 4. Attack type results ----------
st.subheader("4. Attack-type classifier")
a, b = st.columns(2)
with a:
    st.write("**Confusion matrix** (rows = real type, columns = predicted)")
    st.dataframe(ev["attack_cm"].style.background_gradient(cmap="Blues"), use_container_width=True)
with b:
    st.write("**Precision / recall / F1 per type**")
    st.dataframe(ev["attack_report"].round(2), use_container_width=True)

# ---------- 5. Limitations ----------
st.subheader("5. Known limitations")
st.markdown(
    """
- **Unseen attacks:** about 69% of records wrongly labeled *Probe* came from attack
  types that never appear in the training data (e.g. processtable, snmpguess, mailbomb).
- **Rare attack types:** guess_passwd (53 training records) and warezmaster (20) are
  far less represented than neptune (41,214), so they are classified poorly.
- **Old dataset:** NSL-KDD is derived from 1999 data and may not reflect modern attacks.
- **Threshold choice:** the 0.3 threshold was chosen using the test set results.
- **Attack type is a best guess:** it is most reliable for DoS and weakest for U2R.
"""
)