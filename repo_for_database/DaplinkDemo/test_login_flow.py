#!/usr/bin/env python3
"""
Test script to verify login flow works correctly
"""

import streamlit as st
import requests
import json

# Backend API configuration
BACKEND_URL = "http://localhost:3000"

def test_login_flow():
    """Test the complete login flow"""
    st.title("🧪 Login Flow Test")
    
    # Test 1: Backend health check
    st.header("1️⃣ Backend Health Check")
    try:
        response = requests.get(f"{BACKEND_URL}/healthz", timeout=5)
        if response.status_code == 200:
            st.success(f"✅ Backend is healthy: {response.status_code}")
            st.json(response.json())
        else:
            st.error(f"❌ Backend health check failed: {response.status_code}")
            return
    except Exception as e:
        st.error(f"❌ Cannot connect to backend: {str(e)}")
        st.info("Make sure backend is running on localhost:3000")
        return
    
    # Test 2: Auth endpoint check
    st.header("2️⃣ Auth Endpoint Check")
    try:
        response = requests.get(f"{BACKEND_URL}/auth/_alive", timeout=5)
        if response.status_code == 200:
            st.success(f"✅ Auth endpoint is alive: {response.status_code}")
            st.json(response.json())
        else:
            st.error(f"❌ Auth endpoint check failed: {response.status_code}")
            return
    except Exception as e:
        st.error(f"❌ Auth endpoint error: {str(e)}")
        return
    
    # Test 3: Test registration
    st.header("3️⃣ Test Registration")
    
    with st.form("test_registration"):
        test_email = st.text_input("Test Email", value=f"test_{int(time.time())}@example.com")
        test_password = st.text_input("Test Password", value="123456", type="password")
        test_username = st.text_input("Test Username", value=f"testuser_{int(time_time())}")
        test_phone = st.text_input("Test Phone", value=f"+1-555-{int(time.time()) % 10000:04d}")
        
        if st.form_submit_button("Test Registration"):
            try:
                payload = {
                    "username": test_username,
                    "email": test_email,
                    "password": test_password,
                    "phone": test_phone,
                    "birthday": "1990-01-01"
                }
                
                response = requests.post(f"{BACKEND_URL}/auth/register", json=payload, timeout=10)
                
                if response.status_code == 201:
                    st.success(f"✅ Registration successful: {response.status_code}")
                    st.json(response.json())
                else:
                    st.error(f"❌ Registration failed: {response.status_code}")
                    st.json(response.json())
                    
            except Exception as e:
                st.error(f"❌ Registration error: {str(e)}")
    
    # Test 4: Test login
    st.header("4️⃣ Test Login")
    
    with st.form("test_login"):
        login_email = st.text_input("Login Email", value=test_email if 'test_email' in locals() else "")
        login_password = st.text_input("Login Password", value="123456", type="password")
        
        if st.form_submit_button("Test Login"):
            try:
                payload = {
                    "identifier": login_email,
                    "password": login_password
                }
                
                response = requests.post(f"{BACKEND_URL}/auth/login", json=payload, timeout=10)
                
                if response.status_code == 200:
                    st.success(f"✅ Login successful: {response.status_code}")
                    st.json(response.json())
                    
                    # Test session state simulation
                    st.header("5️⃣ Session State Test")
                    st.success("✅ Login would set session state:")
                    st.json({
                        "authenticated": True,
                        "user_data": response.json()
                    })
                    
                else:
                    st.error(f"❌ Login failed: {response.status_code}")
                    st.json(response.json())
                    
            except Exception as e:
                st.error(f"❌ Login error: {str(e)}")
    
    st.markdown("---")
    st.info("""
    **Instructions:**
    1. Make sure backend is running on localhost:3000
    2. Run this test to verify API endpoints work
    3. Then test the full Streamlit app with: `streamlit run run_auth_app.py`
    """)

if __name__ == "__main__":
    import time
    test_login_flow()
