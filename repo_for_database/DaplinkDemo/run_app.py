#!/usr/bin/env python3
"""
Dental Valuation Professional Suite Launcher
This script starts the login page and handles authentication flow.
"""

import streamlit as st
import subprocess
import sys
import os

def main():
    st.set_page_config(
        page_title="Dental Valuation - Launcher",
        page_icon="🦷",
        layout="centered"
    )
    
    st.markdown("""
    <div style="text-align: center; padding: 2rem;">
        <h1>🦷 Dental Valuation Professional Suite</h1>
        <p style="font-size: 1.2rem; color: #666;">Choose how to start the application</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🔐 Start with Login")
        st.markdown("""
        - Professional authentication system
        - User registration and management
        - Secure access to all features
        """)
        if st.button("🚀 Launch Login Page", use_container_width=True):
            st.info("Starting login page... Please wait.")
            # In a real deployment, this would redirect to login.py
            st.markdown("**To start with login, run:** `streamlit run login.py`")
    
    with col2:
        st.markdown("### 🎯 Direct Access (Demo)")
        st.markdown("""
        - Skip authentication for demo purposes
        - Access all features immediately
        - Perfect for presentations
        """)
        if st.button("🎪 Launch Demo Mode", use_container_width=True):
            st.info("Starting demo mode... Please wait.")
            # In a real deployment, this would redirect to frontend.py
            st.markdown("**To start demo mode, run:** `streamlit run frontend.py`")
    
    st.markdown("---")
    st.markdown("### 📋 Quick Start Instructions")
    
    st.markdown("""
    **Option 1: Professional Mode (Recommended)**
    ```bash
    # Install dependencies
    pip install -r requirements.txt
    
    # Start with login system
    streamlit run login.py
    ```
    
    **Option 2: Demo Mode**
    ```bash
    # Install dependencies
    pip install -r requirements.txt
    
    # Start directly (skip login)
    streamlit run frontend.py
    ```
    
    **Demo Credentials:**
    - Username: `demo_user`
    - Password: `demo123`
    """)
    
    st.markdown("---")
    st.markdown("### 🎯 Demo Questions for Live Presentation")
    
    st.markdown("""
    **Quick Q&A Examples:**
    1. "Show service mix by revenue with a chart"
    2. "Within Restorative, what is each doctor's revenue share?"
    3. "Explain how SDE is computed for this clinic"
    4. "Show the monthly revenue trend for the last 12 months"
    
    **Workflow Demo:**
    1. Load sample data → Generate JSON → Create Report
    2. Ask detailed questions with visualizations
    3. Download reports and data slices
    """)

if __name__ == "__main__":
    main()
