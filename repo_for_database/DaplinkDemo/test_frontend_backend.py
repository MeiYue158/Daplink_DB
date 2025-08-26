#!/usr/bin/env python3
"""
Frontend-Backend Connection Test

This script tests the connection between the Streamlit frontend and Node.js backend.
Run this to verify everything is working before starting the Streamlit app.
"""

import requests
import json
import sys

def test_backend_connection():
    """Test if the backend is accessible and responding"""
    print("🧪 Testing Backend Connection...")
    
    backend_url = "http://localhost:3000"
    
    # Test 1: Health check
    print("\n1️⃣ Testing /healthz...")
    try:
        response = requests.get(f"{backend_url}/healthz", timeout=5)
        if response.status_code == 200:
            print("✅ Health check OK:", response.json())
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Health check failed: {e}")
        return False
    
    # Test 2: Auth alive
    print("\n2️⃣ Testing /auth/_alive...")
    try:
        response = requests.get(f"{backend_url}/auth/_alive", timeout=5)
        if response.status_code == 200:
            print("✅ Auth alive OK:", response.json())
        else:
            print(f"❌ Auth alive failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Auth alive failed: {e}")
        return False
    
    return True

def test_user_registration():
    """Test user registration with the backend"""
    print("\n3️⃣ Testing User Registration...")
    
    backend_url = "http://localhost:3000"
    
    # Generate unique test data
    import time
    suffix = int(time.time())
    test_user = {
        "username": f"testuser_{suffix}",
        "email": f"test_{suffix}@example.com",
        "password": "123456",
        "organization": {
            "name": "TEST_ORG",
            "company_size": "1-10"
        }
    }
    
    try:
        response = requests.post(
            f"{backend_url}/auth/register",
            json=test_user,
            timeout=10
        )
        
        if response.status_code == 201:
            print("✅ Registration successful:", response.json())
            return test_user
        else:
            print(f"❌ Registration failed: {response.status_code}")
            print("Response:", response.json())
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Registration failed: {e}")
        return None

def test_user_login(test_user):
    """Test user login with the backend"""
    if not test_user:
        print("\n4️⃣ Skipping login test (registration failed)")
        return False
    
    print("\n4️⃣ Testing User Login...")
    
    backend_url = "http://localhost:3000"
    
    login_data = {
        "identifier": test_user["email"],
        "password": test_user["password"]
    }
    
    try:
        response = requests.post(
            f"{backend_url}/auth/login",
            json=login_data,
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ Login successful:", response.json())
            return True
        else:
            print(f"❌ Login failed: {response.status_code}")
            print("Response:", response.json())
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Login failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Frontend-Backend Connection Test")
    print("=" * 50)
    
    # Test backend connection
    if not test_backend_connection():
        print("\n❌ Backend connection failed!")
        print("\n🔧 Troubleshooting:")
        print("1. Ensure the backend is running: cd ../../DAPLINK-db/backend && npm run dev")
        print("2. Check that port 3000 is not blocked")
        print("3. Verify environment variables are set correctly")
        sys.exit(1)
    
    # Test user registration
    test_user = test_user_registration()
    
    # Test user login
    login_success = test_user_login(test_user)
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary")
    print("=" * 50)
    
    if test_user and login_success:
        print("🎉 All tests passed! The frontend-backend connection is working correctly.")
        print("\n✅ You can now start the Streamlit app:")
        print("   streamlit run run_auth_app.py")
    else:
        print("❌ Some tests failed. Check the backend logs for more details.")
        print("\n🔧 Next steps:")
        print("1. Check backend logs for error messages")
        print("2. Verify database connectivity")
        print("3. Ensure all tables exist in PostgreSQL")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()
