import streamlit as st

def apply_style():
    st.markdown("""
    <style>
    #MainMenu, footer {visibility: hidden;}
    .block-container {padding-top: 2rem; max-width: 1200px;}

    /* metric cards */
    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 5px solid #2563eb;
        border-radius: 12px;
        padding: 14px 18px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
    }

    /* buttons */
    .stButton > button, .stDownloadButton > button,
    div[data-testid="stFormSubmitButton"] > button {
        border-radius: 10px;
        font-weight: 600;
        padding: 0.5rem 1.2rem;
    }

    /* tabs and expanders */
    button[data-baseweb="tab"] {font-weight: 600;}
    div[data-testid="stExpander"] {
        background: #ffffff;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    /* banner */
    .hero {
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 1.5rem;
        box-shadow: 0 6px 18px rgba(37, 99, 235, 0.25);
    }
    .hero h1 {color: #ffffff; margin: 0; font-size: 2rem; padding: 0;}
    .hero p  {color: #dbeafe; margin: 6px 0 0 0; font-size: 1rem;}
    </style>
    """, unsafe_allow_html=True)

def hero(title, subtitle):
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )