import requests
import json
from datetime import datetime
import time

# Backend API configuration
BACKEND_URL = "http://localhost:3000"

class AuthSystem:
    def __init__(self):
        self.backend_url = BACKEND_URL
        
    def register_user(self, username, email, password, phone=None, birthday=None, role_title=None, organization_name=None, company_size=None):
        """Register a new user with the backend"""
        try:
            payload = {
                "username": username,
                "email": email,
                "password": password
            }
            
            # Add required fields if provided
            if phone:
                payload["phone"] = phone
            if birthday:
                payload["birthday"] = birthday
            if role_title:
                payload["role_title"] = role_title
            
            # Add organization if provided
            if organization_name:
                payload["organization"] = {
                    "name": organization_name,
                    "company_size": company_size or "1-10"
                }
            
            response = requests.post(
                f"{self.backend_url}/auth/register",
                json=payload,
                timeout=10
            )
            
            if response.status_code == 201:
                return {"success": True, "data": response.json()}
            else:
                return {"success": False, "error": response.json().get("error", "Registration failed")}
                
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": f"Connection error: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"Unexpected error: {str(e)}"}
    
    def login_user(self, identifier, password):
        """Login user with email/username and password"""
        try:
            payload = {
                "identifier": identifier,
                "password": password
            }
            
            response = requests.post(
                f"{self.backend_url}/auth/login",
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {"success": True, "data": response.json()}
            else:
                return {"success": False, "error": response.json().get("error", "Login failed")}
                
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": f"Connection error: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"Unexpected error: {str(e)}"}
    
    def check_backend_health(self):
        """Check if backend is accessible"""
        try:
            response = requests.get(f"{self.backend_url}/healthz", timeout=5)
            return response.status_code == 200
        except:
            return False

    def upload_file(self, user_id, file_obj, category, file_type):
        """Upload a file to the backend"""
        try:
            if not file_obj:
                return {"success": False, "error": "No file selected"}
            
            # Prepare form data
            form_data = {
                'owner_id': str(user_id),
                'category': category,
                'file_type': file_type  # 'csv' or 'pdf'
            }
            
            files = {
                'file': (file_obj.name, file_obj.getvalue(), file_obj.type)
            }
            
            response = requests.post(
                f"{self.backend_url}/files/upload",
                data=form_data,
                files=files,
                timeout=120
            )
            
            if response.status_code == 201:
                return {"success": True, "data": response.json()}
            else:
                return {"success": False, "error": response.json().get("message", "Upload failed")}
                
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": f"Connection error: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"Unexpected error: {str(e)}"}
    
    def get_user_files(self, user_id):
        """Get list of user's uploaded files"""
        try:
            response = requests.get(
                f"{self.backend_url}/files/user/{user_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                return {"success": True, "data": response.json()}
            else:
                return {"success": False, "error": response.json().get("message", "Failed to fetch files")}
                
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": f"Connection error: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"Unexpected error: {str(e)}"}
    
    def verify_files_in_database(self, upload_results):
        """Verify that uploaded files are actually stored in the database"""
        try:
            # Extract file IDs from upload results
            file_ids = [result.get("file_id") for result in upload_results.values() if result.get("file_id")]
            
            if not file_ids:
                return {"success": False, "error": "No file IDs to verify"}
            
            # Query database for each file ID
            verification_data = {}
            for file_type, result in upload_results.items():
                file_id = result.get("file_id")
                if file_id:
                    # Query the specific file in database
                    response = requests.get(
                        f"{self.backend_url}/files/{file_id}",
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        file_data = response.json()
                        verification_data[file_type] = {
                            "file_id": file_id,
                            "database_status": "✅ Found",
                            "file_details": file_data,
                            "storage_path": file_data.get("storage_path", "N/A"),
                            "upload_time": file_data.get("uploaded_at", "N/A")
                        }
                    else:
                        verification_data[file_type] = {
                            "file_id": file_id,
                            "database_status": "❌ Not Found",
                            "error": f"HTTP {response.status_code}"
                        }
            
            return {
                "success": True,
                "data": {
                    "verification_summary": verification_data,
                    "total_files": len(file_ids),
                    "files_found": len([v for v in verification_data.values() if v["database_status"] == "✅ Found"]),
                    "files_missing": len([v for v in verification_data.values() if v["database_status"] == "❌ Not Found"])
                }
            }
                
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": f"Connection error: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"Verification error: {str(e)}"}
