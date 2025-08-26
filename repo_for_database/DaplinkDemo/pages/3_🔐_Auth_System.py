import streamlit as st
import json
from datetime import datetime
import time

# Import AuthSystem from utils module
from utils.auth_backend_api import AuthSystem

# Backend API configuration
BACKEND_URL = "http://localhost:3000"

def show_login_page():
    """Display the login page"""
    st.markdown("""
    <style>
    .main {
        background: white;
        padding: 0;
        margin: 0;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    .login-container {
        background: white;
        border-radius: 15px;
        padding: 3rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        max-width: 500px;
        margin: 2rem auto;
        border: 1px solid #e5e7eb;
    }
    
    .register-container {
        background: white;
        border-radius: 15px;
        padding: 3rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        max-width: 600px;
        margin: 2rem auto;
        border: 1px solid #e5e7eb;
    }
    
    .form-group {
        margin-bottom: 1.5rem;
    }
    
    .form-group label {
        display: block;
        margin-bottom: 0.5rem;
        font-weight: 600;
        color: #374151;
    }
    
    .form-group input, .form-group select {
        width: 100%;
        padding: 0.75rem;
        border: 1px solid #d1d5db;
        border-radius: 0.5rem;
        font-size: 1rem;
        transition: border-color 0.2s;
    }
    
    .form-group input:focus, .form-group select:focus {
        outline: none;
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }
    
    .btn-primary {
        background: #3b82f6;
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 0.5rem;
        font-size: 1rem;
        font-weight: 600;
        cursor: pointer;
        transition: background-color 0.2s;
        width: 100%;
        margin-bottom: 1rem;
    }
    
    .btn-primary:hover {
        background: #2563eb;
    }
    
    .btn-secondary {
        background: #6b7280;
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 0.5rem;
        font-size: 1rem;
        font-weight: 600;
        cursor: pointer;
        transition: background-color 0.2s;
        width: 100%;
    }
    
    .btn-secondary:hover {
        background: #4b5563;
    }
    
    .link {
        color: #3b82f6;
        text-decoration: none;
        cursor: pointer;
    }
    
    .link:hover {
        text-decoration: underline;
    }
    
    .error {
        color: #dc2626;
        background: #fef2f2;
        border: 1px solid #fecaca;
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    
    .success {
        color: #059669;
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    
    .required {
        color: #dc2626;
    }
    
    .optional {
        color: #6b7280;
        font-size: 0.875rem;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Check backend health
    auth_system = AuthSystem()
    backend_healthy = auth_system.check_backend_health()
    
    if not backend_healthy:
        st.error("⚠️ Backend server is not accessible. Please ensure the backend is running on localhost:3000")
        st.info("To start the backend:\n1. cd DAPLINK-db/backend\n2. export DATABASE_URL='postgresql://app:secret@localhost:5433/mydb'\n3. export PORT=3000\n4. node src/index.js")
        return
    
    # Tabs for login and registration
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Create Account"])
    
    with tab1:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.markdown('<h2 style="text-align: center; margin-bottom: 2rem;">Welcome Back</h2>', unsafe_allow_html=True)
        
        with st.form("login_form"):
            identifier = st.text_input("Email or Username", placeholder="Enter your email or username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            col1, col2 = st.columns([1, 1])
            with col1:
                submit_login = st.form_submit_button("Login", use_container_width=True)
            with col2:
                if st.form_submit_button("Clear", use_container_width=True):
                    st.rerun()
        
        if submit_login and identifier and password:
            result = auth_system.login_user(identifier, password)
            if result["success"]:
                st.success("✅ Login successful!")
                # Store user info in session state
                st.session_state.authenticated = True
                st.session_state.user_data = result["data"]
                # Force page rerun to show main app
                st.rerun()
            else:
                st.error(f"❌ Login failed: {result['error']}")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with tab2:
        st.markdown('<div class="register-container">', unsafe_allow_html=True)
        st.markdown('<h2 style="text-align: center; margin-bottom: 2rem;">Create New Account</h2>', unsafe_allow_html=True)
        
        with st.form("register_form"):
            # Required fields (NOT NULL in database)
            st.markdown('<h4 style="color: #374151; margin-bottom: 1rem;">Required Information</h4>', unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                username = st.text_input("Username *", placeholder="Choose a username", help="Username is required and must be unique")
            with col2:
                email = st.text_input("Email *", placeholder="Enter your email", help="Email is required and must be unique")
            
            col1, col2 = st.columns(2)
            with col1:
                password = st.text_input("Password *", type="password", placeholder="Choose a password", help="Password is required")
            with col2:
                confirm_password = st.text_input("Confirm Password *", type="password", placeholder="Confirm your password", help="Please confirm your password")
            
            col1, col2 = st.columns(2)
            with col1:
                phone = st.text_input("Phone *", placeholder="Enter your phone number", help="Phone number is required and must be unique")
            with col2:
                birthday = st.date_input("Birthday *", help="Birthday is required")
            
            # Optional fields
            st.markdown('<h4 style="color: #374151; margin-bottom: 1rem;">Optional Information</h4>', unsafe_allow_html=True)
            
            role_title = st.text_input("Role/Title", placeholder="e.g., Dentist, Manager", help="Your role or job title (optional)")
            
            # Organization section
            st.markdown('<h4 style="color: #374151; margin-bottom: 1rem;">Organization (Optional)</h4>', unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                org_name = st.text_input("Organization Name", placeholder="e.g., DAPLINK Dental", help="Your organization name (optional)")
            with col2:
                company_size = st.selectbox(
                    "Company Size",
                    ["", "1-10", "11-50", "51-200", "201-1000", "1000+"],
                    help="Number of employees (optional)"
                )
            
            # Form submission
            col1, col2 = st.columns([1, 1])
            with col1:
                submit_register = st.form_submit_button("Register", use_container_width=True)
            with col2:
                if st.form_submit_button("Clear", use_container_width=True):
                    st.rerun()
        
        if submit_register:
            # Validation
            errors = []
            
            if not username:
                errors.append("Username is required")
            if not email:
                errors.append("Email is required")
            if not password:
                errors.append("Password is required")
            if not phone:
                errors.append("Phone number is required")
            if not birthday:
                errors.append("Birthday is required")
            
            if password != confirm_password:
                errors.append("Passwords do not match")
            
            if len(password) < 6:
                errors.append("Password must be at least 6 characters long")
            
            if errors:
                for error in errors:
                    st.error(f"❌ {error}")
            else:
                # Prepare registration data
                registration_data = {
                    "username": username,
                    "email": email,
                    "password": password,
                    "phone": phone,
                    "birthday": birthday.strftime("%Y-%m-%d"),
                    "role_title": role_title if role_title else None
                }
                
                # Add organization if provided
                if org_name:
                    registration_data["organization"] = {
                        "name": org_name,
                        "company_size": company_size if company_size else None
                    }
                
                # Attempt registration
                result = auth_system.register_user(
                    username=username,
                    email=email,
                    password=password,
                    phone=phone,
                    birthday=birthday.strftime("%Y-%m-%d"),
                    role_title=role_title if role_title else None,
                    organization_name=org_name if org_name else None,
                    company_size=company_size if company_size else None
                )
                
                if result["success"]:
                    st.success("✅ Account created successfully!")
                    st.info("You can now login with your email/username and password")
                    # Switch to login tab
                    st.session_state.show_login = True
                else:
                    st.error(f"❌ Registration failed: {result['error']}")
        
        st.markdown('</div>', unsafe_allow_html=True)

def show_main_app():
    """Display the main application after successful login"""
    st.markdown("""
    <style>
    .main {
        background: white;
        padding: 2rem;
    }
    
    .user-info {
        background: #f8fafc;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 2rem;
        border: 1px solid #e5e7eb;
    }
    
    .logout-btn {
        background: #ef4444;
        color: white;
        border: none;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        cursor: pointer;
    }
    
    .file-upload-section {
        background: #f8fafc;
        border-radius: 15px;
        padding: 2rem;
        margin-bottom: 2rem;
        border: 1px solid #e5e7eb;
    }
    
    .feature-section {
        background: white;
        border-radius: 15px;
        padding: 2rem;
        margin-bottom: 2rem;
        border: 1px solid #e5e7eb;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    }
    
    .upload-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 1rem;
        margin: 1rem 0;
    }
    
    .upload-item {
        background: white;
        border-radius: 10px;
        padding: 1rem;
        border: 2px dashed #d1d5db;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .upload-item:hover {
        border-color: #3b82f6;
        background: #f0f9ff;
    }
    
    .upload-item.uploaded {
        border-color: #10b981;
        background: #f0fdf4;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize auth system
    auth_system = AuthSystem()
    
    # User info header - use user_data from session state
    user_data = st.session_state.get("user_data", {})
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"""
        <div class="user-info">
            <h2>Welcome, {user_data.get('username', user_data.get('email', 'User'))}! 🎉</h2>
            <p><strong>Email:</strong> {user_data.get('email', 'N/A')}</p>
            <p><strong>User ID:</strong> {user_data.get('user_id', 'N/A')}</p>
            <p><strong>Organization ID:</strong> {user_data.get('organization_id', 'N/A')}</p>
            <p><strong>Phone:</strong> {user_data.get('phone', 'N/A')}</p>
            <p><strong>Birthday:</strong> {user_data.get('birthday', 'N/A')}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        if st.button("Logout", key="logout_btn"):
            # Clear all session state
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    
    # Main application content
    st.title("🦷 DAPLINK Dental Practice Valuation System")
    st.markdown("---")
    
    # Step 1: File Upload Interface
    st.header("📁 Step 1: Upload Your Clinic Data Files")
    st.markdown("Upload the four essential files to begin your dental practice valuation analysis.")
    
    with st.container():
        st.markdown('<div class="file-upload-section">', unsafe_allow_html=True)
        
        # File type selection
        file_type = st.selectbox(
            "Select file type:",
            ["CSV", "PDF"],
            help="Choose whether to upload CSV files or PDF documents"
        )
        
        if file_type == "CSV":
            st.markdown("#### 📊 Upload CSV Files")
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Financial Data**")
                pnl_file = st.file_uploader("Upload P&L Statement (CSV)", type="csv", key="pnl_csv")
                tax_file = st.file_uploader("Upload Tax Return (CSV)", type="csv", key="tax_csv")
            
            with col2:
                st.markdown("**Clinical Data**")
                procedure_file = st.file_uploader("Upload Procedures Data (CSV)", type="csv", key="procedure_csv")
                productivity_file = st.file_uploader("Upload Productivity Data (CSV)", type="csv", key="productivity_csv")
            
            # Load sample data button
            if st.button("📥 Load bundled sample raw data", key="load_sample_csv"):
                try:
                    # Load sample CSV files
                    import pandas as pd
                    pnl_data = pd.read_csv("demo_raw/pnl.csv")
                    tax_data = pd.read_csv("demo_raw/tax_return.csv")
                    procedure_data = pd.read_csv("demo_raw/procedures.csv")
                    productivity_data = pd.read_csv("demo_raw/productivity.csv")
                    
                    st.session_state["raw"] = {
                        "pnl": pnl_data,
                        "tax_return": tax_data,
                        "procedures": procedure_data,
                        "productivity": productivity_data
                    }
                    st.success("✅ Sample data loaded successfully!")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error loading sample data: {str(e)}")
            
            # Process uploaded CSV files
            if pnl_file or tax_file or procedure_file or productivity_file:
                raw_data = {}
                upload_results = {}
                
                # Upload files to backend
                user_id = st.session_state.get("user_data", {}).get("user_id")
                if not user_id:
                    st.error("❌ User session not found. Please login again.")
                    return
                
                # Upload P&L file
                if pnl_file:
                    result = auth_system.upload_file(user_id, pnl_file, 'p_and_l', 'csv')
                    if result["success"]:
                        st.success(f"✅ P&L file uploaded: {pnl_file.name}")
                        upload_results["pnl"] = result["data"]
                        # Load data for processing
                        raw_data["pnl"] = pd.read_csv(pnl_file)
                    else:
                        st.error(f"❌ P&L upload failed: {result['error']}")
                
                # Upload Tax Return file
                if tax_file:
                    result = auth_system.upload_file(user_id, tax_file, 'tax_return', 'csv')
                    if result["success"]:
                        st.success(f"✅ Tax Return file uploaded: {tax_file.name}")
                        upload_results["tax_return"] = result["data"]
                        # Load data for processing
                        raw_data["tax_return"] = pd.read_csv(tax_file)
                    else:
                        st.error(f"❌ Tax Return upload failed: {result['error']}")
                
                # Upload Procedures file
                if procedure_file:
                    result = auth_system.upload_file(user_id, procedure_file, 'procedures', 'csv')
                    if result["success"]:
                        st.success(f"✅ Procedures file uploaded: {procedure_file.name}")
                        upload_results["procedures"] = result["data"]
                        # Load data for processing
                        raw_data["procedures"] = pd.read_csv(procedure_file)
                    else:
                        st.error(f"❌ Procedures upload failed: {result['error']}")
                
                # Upload Productivity file
                if productivity_file:
                    result = auth_system.upload_file(user_id, productivity_file, 'productivity', 'csv')
                    if result["success"]:
                        st.success(f"✅ Productivity file uploaded: {productivity_file.name}")
                        upload_results["productivity"] = result["data"]
                        # Load data for processing
                        raw_data["productivity"] = pd.read_csv(productivity_file)
                    else:
                        st.error(f"❌ Productivity upload failed: {result['error']}")
                
                # Store data in session state if uploads were successful
                if raw_data and len(upload_results) > 0:
                    st.session_state["raw"] = raw_data
                    st.session_state["upload_results"] = upload_results
                    st.success(f"✅ {len(upload_results)} files uploaded successfully to database!")
                    
                    # Show upload summary
                    with st.expander("📋 Upload Summary", expanded=True):
                        for category, result in upload_results.items():
                            st.markdown(f"**{category.replace('_', ' ').title()}:**")
                            st.json(result)
        
        else:  # PDF upload
            st.markdown("#### 📄 Upload PDF Documents")
            st.markdown("Upload scanned or digital PDF documents. Our AI will automatically detect the document type and extract structured data.")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Financial Documents**")
                pnl_pdf = st.file_uploader("Upload P&L Statement (PDF)", type="pdf", key="pnl_pdf")
                tax_pdf = st.file_uploader("Upload Tax Return (PDF)", type="pdf", key="tax_pdf")
            
            with col2:
                st.markdown("**Clinical Documents**")
                procedure_pdf = st.file_uploader("Upload Procedures Report (PDF)", type="pdf", key="procedure_pdf")
                productivity_pdf = st.file_uploader("Upload Productivity Report (PDF)", type="pdf", key="productivity_pdf")
            
            # Load sample PDFs button
            if st.button("📥 Load sample PDF documents", key="load_sample_pdf"):
                st.info("📋 Sample PDF documents would be loaded here. For demo purposes, you can upload the provided PDF files.")
            
            # Process uploaded PDF files
            pdf_files = {
                "pnl": pnl_pdf,
                "tax_return": tax_pdf,
                "procedures": procedure_pdf,
                "productivity": productivity_pdf
            }
            
            uploaded_pdfs = {k: v for k, v in pdf_files.items() if v is not None}
            
            if uploaded_pdfs:
                st.markdown("#### 🔍 Processing PDF Documents")
                
                # Check user authentication status before upload
                if not st.session_state.get("authenticated"):
                    st.error("❌ You are not authenticated. Please login first.")
                    return
                
                if not st.session_state.get("user_data"):
                    st.error("❌ User data not found. Please login again.")
                    return
                
                # Upload files to backend first
                user_id = st.session_state.get("user_data", {}).get("user_id")
                
                # Debug: Show user session info
                st.info(f"🔍 Debug: User session data: {st.session_state.get('user_data', {})}")
                st.info(f"🔍 Debug: User ID: {user_id}")
                st.info(f"🔍 Debug: User ID type: {type(user_id)}")
                st.info(f"🔍 Debug: User ID length: {len(str(user_id)) if user_id else 'N/A'}")
                
                if not user_id:
                    st.error("❌ User session not found. Please login again.")
                    st.error("🔍 Debug: Please check if you are properly logged in")
                    st.error("🔍 Debug: Try logging out and logging in again")
                    return
                
                # Validate UUID format
                import re
                uuid_pattern = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', re.IGNORECASE)
                if not uuid_pattern.match(str(user_id)):
                    st.error(f"❌ Invalid user ID format: {user_id}")
                    st.error("🔍 Debug: User ID should be a valid UUID format")
                    st.error("🔍 Debug: Please login again to get a valid user ID")
                    return
                
                upload_results = {}
                processed_data = {}
                
                # Upload each PDF file
                for file_type, pdf_file in uploaded_pdfs.items():
                    # Map file_type to category
                    category_map = {
                        "pnl": "p_and_l",
                        "tax_return": "tax_return", 
                        "procedures": "procedures",
                        "productivity": "productivity"
                    }
                    category = category_map[file_type]
                    
                    # Upload to backend
                    st.info(f"🔄 Uploading {pdf_file.name} to backend...")
                    st.info(f"   User ID: {user_id}")
                    st.info(f"   Category: {category}")
                    st.info(f"   File Type: pdf")
                    
                    result = auth_system.upload_file(user_id, pdf_file, category, 'pdf')
                    
                    st.info(f"📥 Upload Result: {result}")
                    
                    if result["success"]:
                        st.success(f"✅ {file_type.replace('_', ' ').title()} PDF uploaded: {pdf_file.name}")
                        upload_results[file_type] = result["data"]
                    else:
                        st.error(f"❌ {file_type.replace('_', ' ').title()} PDF upload failed: {result['error']}")
                        continue
                
                # Store upload results
                if upload_results:
                    st.session_state["upload_results"] = upload_results
                
                # Initialize PDF processor for data extraction
                try:
                    from pdf_processor import get_pdf_processor
                    pdf_processor = get_pdf_processor()
                    
                    # Process each uploaded PDF for data extraction
                    for file_type, pdf_file in uploaded_pdfs.items():
                        with st.expander(f"Processing {file_type.replace('_', ' ').title()} PDF", expanded=True):
                            st.info(f"🔄 Analyzing {pdf_file.name}...")
                            
                            try:
                                # Process the PDF for data extraction
                                result = pdf_processor.process_pdf(pdf_file, file_type)
                                
                                if "error" not in result:
                                    processed_data[file_type] = result["data"]
                                    st.success(f"✅ Successfully extracted data from {pdf_file.name}")
                                    
                                    # Show preview of extracted data
                                    if not result["data"].empty:
                                        st.markdown(f"**Extracted {len(result['data'])} records:**")
                                        st.dataframe(result["data"].head(), use_container_width=True)
                                        
                                        # Download extracted CSV
                                        csv_data = result["data"].to_csv(index=False)
                                        st.download_button(
                                            label=f"📥 Download {file_type} as CSV",
                                            data=csv_data,
                                            file_name=f"{file_type}_extracted.csv",
                                            mime="text/csv",
                                            key=f"dl_pdf_{file_type}"
                                        )
                                else:
                                    st.error(f"❌ Failed to process {pdf_file.name}: {result['error']}")
                            
                            except Exception as e:
                                # Better error handling for MuPDF errors
                                error_msg = str(e)
                                if "MuPDF error" in error_msg:
                                    st.warning(f"⚠️ PDF processing warning for {pdf_file.name}: MuPDF encountered an issue")
                                    st.info("📋 File uploaded successfully, but data extraction had issues. This may be due to PDF format compatibility.")
                                    # Store basic file info even if processing fails
                                    processed_data[file_type] = {"status": "uploaded", "error": "processing_failed"}
                                else:
                                    st.error(f"❌ Error processing {pdf_file.name}: {error_msg}")
                    
                    # Store processed data in session state
                    if processed_data:
                        st.session_state["raw"] = processed_data
                        st.success("✅ PDF processing completed! Some files may have processing warnings.")
                    
                    # Display database storage confirmation
                    st.markdown("---")
                    st.markdown("### 📊 Database Storage Status")
                    
                    if upload_results:
                        # Create a summary table of uploaded files
                        import pandas as pd
                        
                        storage_data = []
                        for file_type, result in upload_results.items():
                            storage_data.append({
                                "File Type": file_type.replace('_', ' ').title(),
                                "File ID": result.get("file_id", "N/A"),
                                "Database Status": "✅ Stored",
                                "Processing Status": "✅ Success" if file_type in processed_data and "error" not in processed_data.get(file_type, {}) else "⚠️ Processing Failed",
                                "Size (bytes)": result.get("size_bytes", "N/A"),
                                "Category": result.get("category", "N/A")
                            })
                        
                        if storage_data:
                            df = pd.DataFrame(storage_data)
                            st.dataframe(df, use_container_width=True)
                            
                            # Add database verification button
                            if st.button("🔍 Verify Database Records", key="verify_db"):
                                try:
                                    # Query database to confirm file storage
                                    verification_result = auth_system.verify_files_in_database(upload_results)
                                    if verification_result["success"]:
                                        st.success("✅ Database verification successful!")
                                        st.json(verification_result["data"])
                                    else:
                                        st.error(f"❌ Database verification failed: {verification_result['error']}")
                                except Exception as e:
                                    st.error(f"❌ Verification error: {str(e)}")
                    else:
                        st.warning("⚠️ No files were uploaded successfully")
                
                except ImportError:
                    st.warning("⚠️ PDF processor not available. Please install required dependencies.")
                except Exception as e:
                    st.error(f"❌ PDF processing error: {str(e)}")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Step 2: Main Features (only show if files are uploaded)
    if st.session_state.get("raw") is not None:
        st.header("🚀 Step 2: Analysis & Report Generation")
        st.markdown("Your data has been uploaded successfully! Now you can use these powerful features:")
        
        with st.container():
            st.markdown('<div class="feature-section">', unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("""
                ### 📊 PDF Processing
                Upload and analyze dental practice financial documents
                """)
                if st.button("Process PDF", key="pdf_btn"):
                    st.info("PDF processing feature coming soon!")
            
            with col2:
                st.markdown("""
                ### 💰 Valuation Reports
                Generate comprehensive practice valuation reports
                """)
                if st.button("Generate Report", key="report_btn"):
                    st.info("Report generation feature coming soon!")
            
            with col3:
                st.markdown("""
                ### 📈 Analytics
                View practice performance analytics and trends
                """)
                if st.button("View Analytics", key="analytics_btn"):
                    st.info("Analytics feature coming soon!")
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Additional features
            st.markdown('<div class="feature-section">', unsafe_allow_html=True)
            st.markdown("### 🔄 Data Conversion")
            st.markdown("Convert your raw data to standardized JSON format for further analysis.")
            
            if st.button("🔄 Convert to JSON", key="convert_to_json"):
                try:
                    import qa_pipeline as qa
                    json_data = qa.raw_to_json(st.session_state["raw"])
                    st.session_state["json_data"] = json_data
                    st.success("✅ Successfully converted to JSON format!")
                    
                    # Display JSON preview
                    st.markdown("#### 📋 JSON Preview")
                    st.json(json_data)
                    
                except Exception as e:
                    st.error(f"Error converting to JSON: {str(e)}")
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    else:
        st.info("📁 Please upload your clinic data files in Step 1 to access the analysis features.")
    
    # Database connection status
    st.markdown("---")
    st.subheader("🔗 Backend Connection Status")
    
    auth_system = AuthSystem()
    if auth_system.check_backend_health():
        st.success("✅ Backend server is connected and healthy")
    else:
        st.error("❌ Backend server is not accessible")
    
    # Logout button
    st.markdown("---")
    if st.button("🚪 Logout", key="logout_btn_main"):
        st.session_state.authenticated = False
        st.session_state.user_data = None
        st.session_state.raw = None
        st.session_state.json_data = None
        st.rerun()

def main():
    """Main application entry point"""
    st.set_page_config(
        page_title="DAPLINK - Dental Practice Valuation",
        page_icon="🦷",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Initialize session state
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "user_data" not in st.session_state:
        st.session_state.user_data = None
    if "raw" not in st.session_state:
        st.session_state.raw = None
    if "json_data" not in st.session_state:
        st.session_state.json_data = None
    
    # Check authentication status
    if st.session_state.authenticated and st.session_state.user_data:
        show_main_app()
    else:
        show_login_page()

if __name__ == "__main__":
    main()
