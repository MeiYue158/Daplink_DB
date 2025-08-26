import streamlit as st, json, pandas as pd, pathlib
import rag_pipeline_example as rpe
import qa_pipeline as qa
import sqlite3
from datetime import datetime

# Import the PDF processor
from pdf_processor import get_pdf_processor

# Page config
st.set_page_config(
    page_title="Dental Valuation – Professional Suite",
    page_icon="🦷",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional blue theme
st.markdown("""
<style>
    /* Main styling */
    .main {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
        color: white;
        padding: 2rem;
        border-radius: 0 0 20px 20px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(30, 64, 175, 0.2);
    }
    
    .main-header h1 {
        color: white;
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .main-header p {
        color: #e0e7ff;
        font-size: 1.1rem;
        margin: 0;
    }
    
    /* User info styling */
    .user-info {
        background: white;
        border-radius: 15px;
        padding: 1rem;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        margin-bottom: 1rem;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(90deg, #3b82f6 0%, #1d4ed8 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4);
    }
    
    /* Secondary button styling */
    .secondary-button {
        background: linear-gradient(90deg, #64748b 0%, #475569 100%) !important;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: white;
        border-radius: 10px 10px 0 0;
        border: 2px solid #e2e8f0;
        border-bottom: none;
        padding: 1rem 2rem;
        font-weight: 600;
        color: #64748b;
    }
    
    .stTabs [aria-selected="true"] {
        background: #3b82f6;
        color: white;
        border-color: #3b82f6;
    }
    
    /* Card styling */
    .metric-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #3b82f6;
    }
    
    .metric-card h3 {
        color: #1e293b;
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    
    .metric-card p {
        color: #64748b;
        font-size: 0.9rem;
        margin: 0;
    }
    
    /* Success/Error messages */
    .success-box {
        background: #dcfce7;
        border: 1px solid #22c55e;
        color: #166534;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    
    .error-box {
        background: #fef2f2;
        border: 1px solid #ef4444;
        color: #991b1b;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    
    .info-box {
        background: #dbeafe;
        border: 1px solid #3b82f6;
        color: #1e40af;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    
    /* Dataframe styling */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    }
    
    /* Chat message styling */
    .chat-message {
        background: white;
        border-radius: 15px;
        padding: 1rem;
        margin: 0.5rem 0;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    }
    
    .chat-message.user {
        background: #eff6ff;
        border-left: 4px solid #3b82f6;
    }
    
    .chat-message.assistant {
        background: #f8fafc;
        border-left: 4px solid #10b981;
    }
</style>
""", unsafe_allow_html=True)

# Check authentication
if 'authenticated' not in st.session_state or not st.session_state.authenticated:
    st.error("Please login first. Run 'streamlit run login.py' to access the login page.")
    st.stop()

# Initialize session state
if "raw" not in st.session_state:
    st.session_state["raw"] = None
if "json_data" not in st.session_state:
    st.session_state["json_data"] = None
if "last_answer" not in st.session_state:
    st.session_state["last_answer"] = None
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

# Header with user info and navigation
current_user = st.session_state.get('current_user', {})
st.markdown(f"""
<div class="main-header">
    <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>
            <h1>🦷 Dental Valuation Professional Suite</h1>
            <p>Welcome back, {current_user.get('username', 'User')} | {current_user.get('role_title', 'Analyst')} at {current_user.get('organization', 'Organization')}</p>
        </div>
        <div style="display: flex; gap: 1rem; align-items: center;">
            <div style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 10px; font-size: 0.9rem;">
                👤 {current_user.get('username', 'User')}
            </div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# User info sidebar
with st.sidebar:
    st.markdown("### 👤 User Profile")
    st.markdown(f"""
    <div class="user-info">
        <strong>Username:</strong> {current_user.get('username', 'N/A')}<br>
        <strong>Email:</strong> {current_user.get('email', 'N/A')}<br>
        <strong>Role:</strong> {current_user.get('role_title', 'N/A')}<br>
        <strong>Organization:</strong> {current_user.get('organization', 'N/A')}
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("👤 Edit Profile", key="sidebar_profile"):
        st.switch_page("pages/2_👤_Profile.py")
    
    if st.button("🚪 Logout", key="sidebar_logout"):
        st.session_state.authenticated = False
        st.session_state.current_user = None
        st.switch_page("login.py")
    
    st.markdown("---")
    st.markdown("### 📊 Quick Stats")
    
    # Calculate some basic stats if data is loaded
    if st.session_state.get("raw"):
        try:
            # Check if P&L data exists and has the expected structure
            pnl_data = st.session_state["raw"].get("pnl")
            if pnl_data is not None and hasattr(pnl_data, 'columns') and "revenue" in pnl_data.columns:
                total_revenue = pnl_data["revenue"].sum()
                avg_monthly = pnl_data["revenue"].mean()
                
                st.markdown(f"""
                <div class="metric-card">
                    <h3>Total Revenue (T12)</h3>
                    <p>${total_revenue:,.0f}</p>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div class="metric-card">
                    <h3>Avg Monthly Revenue</h3>
                    <p>${avg_monthly:,.0f}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.info("📊 P&L data loaded but revenue column not found. Please check your data format.")
                if pnl_data is not None:
                    st.write("Available columns:", list(pnl_data.columns))
        except Exception as e:
            st.warning(f"⚠️ Error calculating revenue stats: {str(e)}")
            st.info("📋 Data may be in a different format than expected.")
    
    if st.session_state.get("json_data"):
        sde = st.session_state["json_data"].get("Total_SDE", 0)
        st.markdown(f"""
        <div class="metric-card">
            <h3>Calculated SDE</h3>
            <p>${sde:,.0f}</p>
        </div>
        """, unsafe_allow_html=True)

# Main tabs
tab_raw, tab_report, tab_qa = st.tabs([
    "📁 Raw → JSON",
    "📊 JSON → Report", 
    "💬 Q&A Chat"
])

# Raw → JSON tab
with tab_raw:
    st.markdown("### 📁 Upload Raw Data Files")
    st.markdown("Upload your clinic's raw data files to convert them into the standardized JSON format for valuation analysis.")
    
    # File type selection
    file_type = st.selectbox(
        "Select file type:",
        ["CSV", "PDF"],
        help="Choose whether to upload CSV files or PDF documents"
    )
    
    if file_type == "CSV":
        # Original CSV upload logic
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📊 Financial Data")
            pnl_file = st.file_uploader("Upload P&L Statement (CSV)", type="csv", key="pnl_csv")
            tax_file = st.file_uploader("Upload Tax Return (CSV)", type="csv", key="tax_csv")
        
        with col2:
            st.markdown("#### 🦷 Clinical Data")
            procedure_file = st.file_uploader("Upload Procedures Data (CSV)", type="csv", key="procedure_csv")
            productivity_file = st.file_uploader("Upload Productivity Data (CSV)", type="csv", key="productivity_csv")
        
        # Load sample data button
        if st.button("📥 Load bundled sample raw data", key="load_sample_csv"):
            try:
                # Load sample CSV files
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
            
            if pnl_file:
                raw_data["pnl"] = pd.read_csv(pnl_file)
                st.success(f"✅ P&L data loaded: {len(raw_data['pnl'])} rows")
            
            if tax_file:
                raw_data["tax_return"] = pd.read_csv(tax_file)
                st.success(f"✅ Tax return data loaded: {len(raw_data['tax_return'])} rows")
            
            if procedure_file:
                raw_data["procedures"] = pd.read_csv(procedure_file)
                st.success(f"✅ Procedures data loaded: {len(raw_data['procedures'])} rows")
            
            if productivity_file:
                raw_data["productivity"] = pd.read_csv(productivity_file)
                st.success(f"✅ Productivity data loaded: {len(raw_data['productivity'])} rows")
            
            if raw_data:
                st.session_state["raw"] = raw_data
                
                # Convert to JSON
                if st.button("🔄 Convert to JSON", key="convert_csv_to_json"):
                    with st.spinner("Converting raw data to JSON format..."):
                        try:
                            json_data = qa.raw_to_json(raw_data)
                            st.session_state["json_data"] = json_data
                            st.success("✅ Successfully converted to JSON format!")
                            
                            # Display JSON preview
                            st.markdown("#### 📋 JSON Preview")
                            st.json(json_data)
                            
                        except Exception as e:
                            st.error(f"Error converting to JSON: {str(e)}")
    
    else:  # PDF upload
        st.markdown("#### 📄 Upload PDF Documents")
        st.markdown("Upload scanned or digital PDF documents. Our AI will automatically detect the document type and extract structured data.")
        
        # Demo mode toggle
        demo_mode = st.checkbox(
            "🔄 Enable Demo Mode (Skip API calls)", 
            value=False,
            help="Enable this to use demo data instead of making API calls. Useful when API quota is exceeded."
        )
        
        if demo_mode:
            st.info("🎭 Demo mode enabled. Will use sample data instead of API calls.")
        
        # PDF upload section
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
            
            # Initialize PDF processor
            pdf_processor = get_pdf_processor()
            processed_data = {}
            
            # Process each uploaded PDF
            for file_type, pdf_file in uploaded_pdfs.items():
                with st.expander(f"Processing {file_type.replace('_', ' ').title()} PDF", expanded=True):
                    st.info(f"🔄 Analyzing {pdf_file.name}...")
                    
                    try:
                        # Process the PDF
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
                        st.error(f"❌ Error processing {pdf_file.name}: {str(e)}")
            
            # Convert processed PDF data to JSON
            if processed_data:
                st.markdown("#### 🔄 Convert to JSON Format")
                
                if st.button("🔄 Convert extracted data to JSON", key="convert_pdf_to_json"):
                    with st.spinner("Converting extracted PDF data to JSON format..."):
                        try:
                            # Convert PDF data to the same format as CSV data
                            raw_data = {}
                            for file_type, df in processed_data.items():
                                raw_data[file_type] = df
                            
                            json_data = qa.raw_to_json(raw_data)
                            st.session_state["json_data"] = json_data
                            st.success("✅ Successfully converted PDF data to JSON format!")
                            
                            # Display JSON preview
                            st.markdown("#### 📋 JSON Preview")
                            st.json(json_data)
                            
                        except Exception as e:
                            st.error(f"Error converting to JSON: {str(e)}")

    raw = st.session_state["raw"]
    if raw is not None:
        st.markdown("### 📊 Data Preview")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**📈 Monthly P&L**")
            st.dataframe(raw["pnl"].head(6), use_container_width=True)
            st.markdown("**📋 Tax Return Summary**")
            st.dataframe(raw["tax_return"].head(6), use_container_width=True)
        with c2:
            st.markdown("**🦷 Service Procedures**")
            st.dataframe(raw["procedures"], use_container_width=True)
            st.markdown("**👨‍⚕️ Provider Productivity**")
            st.dataframe(raw["productivity"].head(8), use_container_width=True)

        st.markdown("---")
        st.markdown("### 🔄 Convert to Valuation JSON")
        clinic_name = st.text_input("🏥 Clinic Name", value="Demo Dental NYC", key="clinic_name")
        
        col1, col2 = st.columns([1, 3])
        with col1:
            if st.button("🔄 Generate JSON", key="generate_json"):
                st.session_state["json_data"] = qa.raw_to_json(raw, clinic_name=clinic_name)
                st.success("✅ Valuation JSON generated successfully!")

        if st.session_state["json_data"] is not None:
            with st.expander("📄 View Generated JSON", expanded=False):
                st.json(st.session_state["json_data"])
            
            st.download_button(
                "💾 Download JSON",
                data=json.dumps(st.session_state["json_data"], indent=2),
                file_name=f"{clinic_name}_valuation.json",
                mime="application/json",
                key="download_json"
            )

# ------------------------------ JSON → Report Tab ------------------------------
with tab_report:
    st.markdown("### 📊 Generate Professional Valuation Report")
    st.markdown("Create comprehensive, investor-ready valuation reports from your clinic data.")
    
    use_prev = st.checkbox(
        "✅ Use JSON from previous step",
        value=st.session_state["json_data"] is not None,
        key="use_prev_json"
    )
    
    data = None
    if use_prev and st.session_state["json_data"] is not None:
        data = st.session_state["json_data"]
        st.markdown("**📄 Using JSON from Raw → JSON step:**")
        with st.expander("View JSON", expanded=False):
            st.json(data)
    else:
        file = st.file_uploader("📁 Upload Clinic JSON", type="json", key="upload_json")
        if file:
            data = json.load(file)

    if data is not None:
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("📋 Generate Outline", key="gen_outline"):
                with st.spinner("🔄 Generating outline..."):
                    outline = rpe.generate_outline(data)
                st.session_state["outline"] = outline
                st.success("✅ Outline generated!")
        
        with col2:
            if st.button("📊 Generate Full Report", key="gen_report"):
                with st.spinner("🔄 Generating full report..."):
                    if "outline" in st.session_state:
                        outline = st.session_state["outline"]
                    else:
                        outline = rpe.generate_outline(data)
                    report_md = rpe.generate_full_report(outline, data)
                st.session_state["report"] = report_md
                st.success("✅ Full report generated!")

        if "report" in st.session_state:
            st.markdown("### 📄 Report Preview")
            st.markdown(st.session_state["report"], unsafe_allow_html=True)
            
            st.download_button(
                "💾 Download Report (Markdown)",
                data=st.session_state["report"],
                file_name=f"{data['Clinic']}_valuation_report.md",
                mime="text/markdown",
                key="download_report"
            )

# ------------------------------ Q&A Chat Tab ------------------------------
with tab_qa:
    st.markdown("### 💬 Interactive Q&A with Your Data")
    st.markdown("Ask detailed questions about your clinic's financial performance and get instant insights with visualizations.")
    
    if st.session_state["raw"] is None:
        st.markdown("""
        <div class="info-box">
            <strong>No data loaded yet!</strong><br>
            Please load sample data or upload your own raw datasets in the "Raw → JSON" tab first.
        </div>
        """, unsafe_allow_html=True)
    
    raw = st.session_state["raw"]
    if raw is not None:
        st.markdown("**💡 Quick Questions (Click to ask):**")
        
        # Quick example buttons
        examples = qa.example_questions()
        cols = st.columns(2)
        for i, example in enumerate(examples):
            with cols[i % 2]:
                if st.button(example, key=f"quick_q_{i}"):
                    try:
                        st.session_state["chat_history"].append({"role": "user", "text": example})
                        result = qa.answer_question(example, raw, json_data=st.session_state.get("json_data"))
                        st.session_state["chat_history"].append({
                            "role": "assistant",
                            "text": result.answer_markdown,
                            "datasets": result.used_datasets,
                            "figure": result.figure,
                        })
                        st.rerun()
                    except Exception as e:
                        st.session_state["chat_history"].append({"role": "assistant", "text": f"❌ Error: {e}"})
                        st.rerun()

        # Chat history
        if st.session_state["chat_history"]:
            st.markdown("### 💭 Conversation History")
            for idx, msg in enumerate(st.session_state["chat_history"]):
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div class="chat-message user">
                        <strong>You:</strong> {msg.get("text", "")}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="chat-message assistant">
                        <strong>Assistant:</strong> {msg.get("text", "")}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Show figure if available
                    fig = msg.get("figure")
                    if fig is not None:
                        st.pyplot(fig)
                    
                    # Show datasets if available
                    datasets = msg.get("datasets") or {}
                    if datasets:
                        with st.expander("📊 Data Used", expanded=False):
                            for name, df in datasets.items():
                                st.markdown(f"**{name}:**")
                                st.dataframe(df, use_container_width=True)
                                csv = df.to_csv(index=False).encode("utf-8")
                                st.download_button(
                                    label=f"💾 Download {name}.csv",
                                    data=csv,
                                    file_name=f"{name}.csv",
                                    mime="text/csv",
                                    key=f"dl_{idx}_{name}"
                                )

        # Chat input
        user_q = st.chat_input("💬 Ask a question about your clinic data...")
        if user_q:
            try:
                st.session_state["chat_history"].append({"role": "user", "text": user_q})
                result = qa.answer_question(user_q, raw, json_data=st.session_state.get("json_data"))
                st.session_state["chat_history"].append({
                    "role": "assistant",
                    "text": result.answer_markdown,
                    "datasets": result.used_datasets,
                    "figure": result.figure,
                })
                st.rerun()
            except Exception as e:
                st.session_state["chat_history"].append({"role": "assistant", "text": f"❌ Error: {e}"})
                st.rerun()

        # Clear chat button
        if st.session_state["chat_history"]:
            if st.button("🗑️ Clear Chat History", key="clear_chat"):
                st.session_state["chat_history"] = []
                st.rerun()
