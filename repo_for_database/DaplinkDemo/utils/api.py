from typing import Optional, Dict, Any
import requests
from .config import BACKEND

class ApiError(Exception): pass

def login_user(identifier: str, password: str, timeout: int = 30) -> Dict[str, Any]:
    r = requests.post(f"{BACKEND}/auth/login", json={"identifier": identifier, "password": password}, timeout=timeout)
    if not r.ok:
        raise ApiError(f"Login failed: {r.status_code} {r.text}")
    return r.json()

def register_user(*, username: str, email: str, phone: Optional[str], birthday: Optional[str],
                  password: str, role_title: Optional[str], organization_name: str,
                  company_size: Optional[str], timeout: int = 30) -> Dict[str, Any]:
    payload = {
        "username": username, "email": email, "phone": phone or None, "birthday": birthday or None,
        "password": password, "role_title": role_title or None,
        "organization": {"name": organization_name, "company_size": company_size or None},
    }
    r = requests.post(f"{BACKEND}/auth/register", json=payload, timeout=timeout)
    if not r.ok:
        raise ApiError(f"Register failed: {r.status_code} {r.text}")
    return r.json()

def upload_user_file(user_id: int, file_obj, category: str, timeout: int = 120) -> Dict[str, Any]:
    if file_obj is None: raise ApiError("No file selected.")
    files = {"file": (file_obj.name, file_obj.getvalue(), getattr(file_obj, "type", None) or "application/octet-stream")}
    data = {"owner_id": str(user_id), "category": category}
    r = requests.post(f"{BACKEND}/files/upload", data=data, files=files, timeout=timeout)
    if not r.ok:
        raise ApiError(f"Upload failed: {r.status_code} {r.text}")
    return r.json()
