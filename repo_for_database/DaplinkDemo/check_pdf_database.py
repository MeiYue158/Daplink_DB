#!/usr/bin/env python3
"""
Script to check if PDF files are stored in the database
"""

import requests
import json
from datetime import datetime

def check_backend_health():
    """Check if backend is running"""
    try:
        response = requests.get("http://localhost:3000/healthz", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running normally")
            return True
        else:
            print(f"❌ Backend response error: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to backend: {e}")
        return False

def get_user_files(user_email):
    """Get user's file list"""
    try:
        # First get user ID by email
        response = requests.get(f"http://localhost:3000/auth/user/{user_email}", timeout=10)
        if response.status_code == 200:
            user_data = response.json()
            user_id = user_data.get('id')
            print(f"✅ User found: {user_email} (ID: {user_id})")
            
            # Get user's files
            files_response = requests.get(f"http://localhost:3000/files/user/{user_id}", timeout=10)
            if files_response.status_code == 200:
                files = files_response.json()
                return files
            else:
                print(f"❌ Failed to get files: {files_response.status_code}")
                return []
        else:
            print(f"❌ User not found: {response.status_code}")
            return []
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return []

def check_specific_file(file_id):
    """Check if specific file exists in database"""
    try:
        response = requests.get(f"http://localhost:3000/files/{file_id}", timeout=10)
        if response.status_code == 200:
            file_data = response.json()
            print(f"✅ File {file_id} exists in database")
            print(f"   File Name: {file_data.get('original_name')}")
            print(f"   Category: {file_data.get('category')}")
            print(f"   Size: {file_data.get('size_bytes')} bytes")
            print(f"   Status: {file_data.get('status')}")
            print(f"   Upload Time: {file_data.get('uploaded_at')}")
            return True
        else:
            print(f"❌ File {file_id} not found: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to check file: {e}")
        return False

def main():
    print("🔍 PDF Database Storage Verification Tool")
    print("=" * 50)
    
    # Check backend
    if not check_backend_health():
        print("\nPlease ensure backend is running:")
        print("cd DAPLINK-db/backend")
        print("export DATABASE_URL='postgresql://app:secret@localhost:5433/mydb'")
        print("export PORT=3000")
        print("node src/index.js")
        return
    
    print("\n📋 Select operation:")
    print("1. Check specific user's files")
    print("2. Check specific file ID")
    print("3. Exit")
    
    choice = input("\nPlease enter choice (1-3): ").strip()
    
    if choice == "1":
        email = input("Please enter user email: ").strip()
        if email:
            print(f"\n🔍 Checking files for user {email}...")
            files = get_user_files(email)
            if files:
                print(f"\n📁 Found {len(files)} files:")
                for i, file in enumerate(files, 1):
                    print(f"\nFile {i}:")
                    print(f"  ID: {file.get('id')}")
                    print(f"  File Name: {file.get('original_name')}")
                    print(f"  Category: {file.get('category')}")
                    print(f"  Size: {file.get('size_bytes')} bytes")
                    print(f"  Status: {file.get('status')}")
                    print(f"  Upload Time: {file.get('uploaded_at')}")
            else:
                print("❌ No files found")
    
    elif choice == "2":
        file_id = input("Please enter file ID: ").strip()
        if file_id:
            print(f"\n🔍 Checking file {file_id}...")
            check_specific_file(file_id)
    
    elif choice == "3":
        print("👋 Exit")
        return
    
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()
