import os, streamlit as st
def get_backend_url() -> str:
    return st.secrets.get("BACKEND_URL") or os.getenv("BACKEND_URL", "http://localhost:3000")
BACKEND = get_backend_url()