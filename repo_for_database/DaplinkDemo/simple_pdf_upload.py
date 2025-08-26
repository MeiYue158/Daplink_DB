import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import os

class SimplePDFUploader:
    def __init__(self):
        self.backend_url = "http://localhost:3000"
    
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
                'file_type': file_type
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

def main():
    st.set_page_config(
        page_title="Simple PDF Upload",
        page_icon="📁",
        layout="wide"
    )
    
    st.title("📁 Simple PDF Upload System")
    st.markdown("---")
    
    # Check backend health
    uploader = SimplePDFUploader()
    backend_healthy = uploader.check_backend_health()
    
    if not backend_healthy:
        st.error("⚠️ Backend server is not accessible. Please ensure the backend is running on localhost:3000")
        st.info("To start the backend:\n1. cd DAPLINK-db/backend\n2. export DATABASE_URL='postgresql://app:secret@localhost:5433/mydb'\n3. export PORT=3000\n4. node src/index.js")
        return
    
    st.success("✅ Backend server is accessible!")
    
    # File upload section
    st.header("📤 Upload PDF Files")
    
    # User ID input (for testing purposes)
    user_id = st.text_input(
        "User ID (UUID)",
        value="88945faf-1cae-4d95-b19c-319a0565560e",
        help="Enter the UUID of the user uploading files"
    )
    
    if not user_id:
        st.warning("Please enter a valid User ID")
        return
    
    # File uploaders
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Financial Documents**")
        pnl_pdf = st.file_uploader("Upload P&L Statement (PDF)", type="pdf", key="pnl_pdf")
        tax_pdf = st.file_uploader("Upload Tax Return (PDF)", type="pdf", key="tax_pdf")
    
    with col2:
        st.markdown("**Clinical Documents**")
        procedure_pdf = st.file_uploader("Upload Procedures Report (PDF)", type="pdf", key="procedure_pdf")
        productivity_pdf = st.file_uploader("Upload Productivity Report (PDF)", type="pdf", key="productivity_pdf")
    
    # Upload button
    if st.button("🚀 Upload All Files", type="primary"):
        if not any([pnl_pdf, tax_pdf, procedure_pdf, productivity_pdf]):
            st.warning("Please select at least one PDF file to upload")
            return
        
        # Upload files
        upload_results = {}
        files_to_upload = {
            "pnl": (pnl_pdf, "p_and_l"),
            "tax_return": (tax_pdf, "tax_return"),
            "procedures": (procedure_pdf, "procedures"),
            "productivity": (productivity_pdf, "productivity")
        }
        
        with st.spinner("Uploading files..."):
            for file_type, (file_obj, category) in files_to_upload.items():
                if file_obj:
                    st.info(f"📤 Uploading {file_type.replace('_', ' ').title()}...")
                    
                    result = uploader.upload_file(user_id, file_obj, category, 'pdf')
                    
                    if result["success"]:
                        st.success(f"✅ {file_type.replace('_', ' ').title()} uploaded successfully!")
                        upload_results[file_type] = result["data"]
                        
                        # Show upload details
                        with st.expander(f"📋 {file_type} Upload Details"):
                            st.json(result["data"])
                    else:
                        st.error(f"❌ {file_type.replace('_', ' ').title()} upload failed: {result['error']}")
        
        if upload_results:
            st.success(f"🎉 Successfully uploaded {len(upload_results)} files!")
            
            # Store results in session state
            st.session_state["upload_results"] = upload_results
            
            # Show summary
            st.header("📊 Upload Summary")
            summary_data = []
            for file_type, data in upload_results.items():
                summary_data.append({
                    "File Type": file_type.replace('_', ' ').title(),
                    "File ID": data.get("file_id", "N/A"),
                    "Category": data.get("category", "N/A"),
                    "Size (bytes)": data.get("size_bytes", "N/A"),
                    "Status": "Uploaded"
                })
            
            if summary_data:
                df = pd.DataFrame(summary_data)
                st.dataframe(df, use_container_width=True)
        else:
            st.error("❌ No files were uploaded successfully")
    
    # Display session state info
    if "upload_results" in st.session_state:
        st.header("📋 Previous Uploads")
        st.json(st.session_state["upload_results"])

if __name__ == "__main__":
    main()
