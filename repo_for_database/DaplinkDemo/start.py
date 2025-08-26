import streamlit as st

st.set_page_config(
    page_title="Dental Valuation - Launcher",
    page_icon="🦷",
    layout="centered"
)

st.markdown("""
# 🦷 Dental Valuation Professional Suite

Choose how to start the application:

## 🔐 Professional Mode (Recommended)
Start with login system for full user management.

**Demo Credentials:**
- Username: `demo_user`
- Password: `demo123`

## 🎯 Demo Mode
Skip authentication for quick demo access.

---

**To start, run one of these commands:**

```bash
# Professional Mode (with login)
streamlit run login.py

# Demo Mode (skip login) - Start with main app
streamlit run main.py
```
""")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 🔐 Professional Mode")
    st.markdown("""
    - User authentication
    - Profile management
    - Organization support
    - Secure access
    """)
    if st.button("🚀 Launch Professional Mode", use_container_width=True):
        st.info("Run: streamlit run login.py")

with col2:
    st.markdown("### 🎯 Demo Mode")
    st.markdown("""
    - Skip authentication
    - Direct access
    - Perfect for demos
    - Quick setup
    """)
    if st.button("🎪 Launch Demo Mode", use_container_width=True):
        st.info("Run: streamlit run main.py")

st.markdown("---")
st.markdown("### 📋 Quick Setup")
st.markdown("""
1. Install dependencies: `pip install -r requirements.txt`
2. Choose your mode above
3. Follow the instructions to start the app
""")

st.markdown("---")
st.markdown("### 📁 New File Structure")
st.markdown("""
```
demo daplink/
├── login.py              # Login page
├── main.py               # Main app entry point
├── pages/                # Streamlit pages
│   ├── 1_🏠_Dashboard.py  # Main dashboard
│   └── 2_👤_Profile.py   # User profile
└── ...
```
""")
