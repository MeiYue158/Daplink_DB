import streamlit as st

# Page config
st.set_page_config(
    page_title="Dental Valuation - Main",
    page_icon="🦷",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Check authentication
if 'authenticated' not in st.session_state or not st.session_state.authenticated:
    st.error("Please login first. Run 'streamlit run login.py' to access the login page.")
    st.stop()

# Redirect to dashboard
st.switch_page("pages/1_🏠_Dashboard.py")
