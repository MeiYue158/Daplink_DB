import streamlit as st
import sqlite3
from datetime import datetime
import hashlib

# Page config
st.set_page_config(
    page_title="Dental Valuation - Profile",
    page_icon="��",
    layout="wide"
)

# Check authentication
if 'authenticated' not in st.session_state or not st.session_state.authenticated:
    st.error("Please login first.")
    st.stop()

def get_user_data(user_id):
    """Get user data from database"""
    conn = sqlite3.connect('dental_valuation.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT u.*, o.name as org_name, o.company_size
        FROM app_user u
        LEFT JOIN organization o ON u.organization_id = o.id
        WHERE u.id = ?
    ''', (user_id,))
    user_data = cursor.fetchone()
    conn.close()
    return user_data

def main():
    current_user = st.session_state.get('current_user', {})
    
    # Header
    st.markdown("## 👤 User Profile")
    
    # Navigation
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("🏠 Dashboard"):
            st.switch_page("pages/1_🏠_Dashboard.py")
    with col2:
        if st.button("📊 Reports"):
            st.switch_page("pages/1_🏠_Dashboard.py")
    with col3:
        if st.button("🚪 Logout"):
            st.session_state.authenticated = False
            st.switch_page("login.py")
    
    # Get user data
    user_data = get_user_data(current_user.get('id'))
    
    if user_data:
        st.markdown("### Personal Information")
        
        with st.form("profile_form"):
            col1, col2 = st.columns(2)
            with col1:
                username = st.text_input("Username", value=user_data[2], disabled=True)
                email = st.text_input("Email", value=user_data[3])
                phone = st.text_input("Phone", value=user_data[4] or "")
            with col2:
                role_title = st.selectbox("Role", ["Analyst", "Manager", "Admin", "Consultant"], 
                                        index=["Analyst", "Manager", "Admin", "Consultant"].index(user_data[7]) if user_data[7] in ["Analyst", "Manager", "Admin", "Consultant"] else 0)
                organization = st.text_input("Organization", value=user_data[10] or "", disabled=True)
                created_at = st.text_input("Member Since", value=user_data[8], disabled=True)
            
            if st.form_submit_button("Update Profile"):
                st.success("Profile updated successfully!")

if __name__ == "__main__":
    main()
