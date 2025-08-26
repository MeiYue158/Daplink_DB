import streamlit as st
import streamlit.components.v1 as components
import yaml
from yaml.loader import SafeLoader
import os
from datetime import datetime
import json
import re

# Import AuthSystem from utils module
from utils.auth_backend_api import AuthSystem

# Page config
st.set_page_config(
    page_title="Dental Valuation - Login",
    page_icon="🦷",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS for clean design matching the image
st.markdown("""
<style>
    /* Remove default margins and padding */
    .main {
        background: white;
        padding: 0;
        margin: 0;
    }
    
    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Main container styling */
    .login-container {
        background: white;
        border-radius: 15px;
        padding: 3rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        max-width: 500px;
        margin: 2rem auto;
        border: 1px solid #e5e7eb;
    }
    
    /* Header styling */
    .header {
        text-align: center;
        margin-bottom: 3rem;
    }
    
    .header h1 {
        color: #374151;
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
    }
    
    .header p {
        color: #6B7280;
        font-size: 1.1rem;
        margin: 0;
    }
    
    /* Form styling */
    .form-container {
        background: white;
        border-radius: 10px;
        padding: 2rem;
        border: 1px solid #e5e7eb;
    }
    
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 2px solid #e5e7eb;
        padding: 0.75rem 1rem;
        font-size: 1rem;
        transition: border-color 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }
    
    .stSelectbox > div > div > select {
        border-radius: 8px;
        border: 2px solid #e5e7eb;
        padding: 0.75rem 1rem;
        font-size: 1rem;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(90deg, #3b82f6 0%, #1d4ed8 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        border-bottom: 1px solid #e5e7eb;
        margin-bottom: 2rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border: none;
        border-radius: 0;
        padding: 1rem 2rem;
        font-weight: 600;
        color: #6B7280;
        border-bottom: 3px solid transparent;
    }
    
    .stTabs [aria-selected="true"] {
        background: transparent;
        color: #dc2626;
        border-bottom: 3px solid #dc2626;
    }
    
    /* Success/Error messages */
    .success-message {
        background: #dcfce7;
        border: 1px solid #22c55e;
        color: #166534;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .error-message {
        background: #fef2f2;
        border: 1px solid #ef4444;
        color: #991b1b;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .info-box {
        background: #dbeafe;
        border: 1px solid #3b82f6;
        color: #1e40af;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    /* Remove extra spacing */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'current_user' not in st.session_state:
    st.session_state.current_user = None

# Initialize auth system
auth_system = AuthSystem()

def authenticate_user(identifier, password):
    """Authenticate user using backend API"""
    result = auth_system.login_user(identifier, password)
    if result["success"]:
        user_data = result["data"]
        return {
            'id': user_data.get('user_id'),
            'username': user_data.get('username'),
            'email': user_data.get('email'),
            'role_title': user_data.get('role_title'),
            'organization': user_data.get('organization_name')
        }
    return None

def register_user(user_data):
    """Register new user using backend API"""
    result = auth_system.register_user(
        username=user_data['username'],
        email=user_data['email'],
        password=user_data['password'],
        phone=user_data.get('phone'),
        birthday=user_data.get('birthday'),
        role_title=user_data.get('role_title'),
        organization_name=user_data.get('organization_name'),
        company_size=user_data.get('company_size')
    )
    return result

# Backend connection check
if not auth_system.check_backend_health():
    st.error("⚠️ Backend server is not accessible. Please ensure the backend is running on localhost:3000")
    st.info("To start the backend:\n1. cd DAPLINK-db/backend\n2. export DATABASE_URL='postgresql://app:secret@localhost:5433/mydb'\n3. export PORT=3000\n4. node src/index.js")
    st.stop()

# Main login interface
def main():
    # Header
    st.markdown('''
        <div class="header">
            <h1>🦷 Dental Valuation</h1>
            <p>Professional Clinic Valuation Platform</p>
        </div>
    ''', unsafe_allow_html=True)
    
    # Login/Register tabs
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        st.markdown('<div class="form-container">', unsafe_allow_html=True)
        st.markdown("### Welcome Back")
        st.markdown("Sign in to access your valuation dashboard")
        
        with st.form("login_form"):
            identifier = st.text_input("Username or Email", placeholder="Enter your username or email", 
                                     value=st.session_state.get("auto_fill_username", ""))
            password = st.text_input("Password", type="password", placeholder="Enter your password",
                                   value=st.session_state.get("auto_fill_password", ""))
            
            submit_button = st.form_submit_button("Sign In", use_container_width=True)
            
            if submit_button:
                if identifier and password:
                    user = authenticate_user(identifier, password)
                    if user:
                        st.session_state.authenticated = True
                        # 修复：使用正确的session state key
                        st.session_state.user_data = {
                            'user_id': user.get('id'),
                            'username': user.get('username'),
                            'email': user.get('email'),
                            'role_title': user.get('role_title'),
                            'organization_name': user.get('organization')
                        }
                        # Clear auto-fill credentials
                        if "auto_fill_username" in st.session_state:
                            del st.session_state.auto_fill_username
                        if "auto_fill_password" in st.session_state:
                            del st.session_state.auto_fill_password
                        st.success("Login successful! Redirecting to dashboard...")
                        # 修复：重定向到正确的页面（现在在pages目录中）
                        st.switch_page("pages/3_🔐_Auth_System.py")
                    else:
                        st.error("Invalid username/email or password")
                else:
                    st.error("Please fill in all fields")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Demo credentials
        st.markdown("""
        <div class="info-box">
            <strong>Demo Credentials:</strong><br>
            Username: demo_user<br>
            Password: demo123
        </div>
        """, unsafe_allow_html=True)
    
    with tab2:
        st.markdown('<div class="form-container">', unsafe_allow_html=True)
        st.markdown("### Create Account")
        st.markdown("Join our platform to start valuing dental clinics")
        
        with st.form("register_form"):
            col1, col2 = st.columns(2)
            with col1:
                username = st.text_input("Username", placeholder="Choose a username")
                email = st.text_input("Email", placeholder="your.email@company.com")
                phone = st.text_input("Phone", placeholder="+1-555-0123")
                birthday = st.date_input("Birthday")
            
            with col2:
                password = st.text_input("Password", type="password", placeholder="Create a password")
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm password")
                role_title = st.selectbox("Role", ["Analyst", "Manager", "Admin", "Consultant"])
                company_size = st.selectbox("Company Size", ["1-10", "11-50", "51-200", "201-500", "500+"])
            
            organization_name = st.text_input("Organization Name", placeholder="Your company name")
            
            register_button = st.form_submit_button("Create Account", use_container_width=True)
            
            if register_button:
                if password != confirm_password:
                    st.error("Passwords do not match")
                elif not all([username, email, password, organization_name]):
                    st.error("Please fill in all required fields")
                else:
                    user_data = {
                        'username': username,
                        'email': email,
                        'phone': phone,
                        'birthday': birthday.strftime('%Y-%m-%d') if birthday else None,
                        'password': password,
                        'role_title': role_title,
                        'organization_name': organization_name,
                        'company_size': company_size
                    }
                    
                    if register_user(user_data):
                        st.success("Account created successfully! You can now login.")
                        # Auto-fill login form with new credentials
                        st.session_state.auto_fill_username = username
                        st.session_state.auto_fill_password = password
                        st.rerun()
                    else:
                        st.error("Registration failed. Username or email may already exist.")
        
        st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()
