#!/usr/bin/env python3
"""
Demo script showcasing the new PDF processing features
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def demo_pdf_features():
    """Demo the new PDF processing capabilities"""
    
    st.set_page_config(
        page_title="PDF Processing Demo",
        page_icon="📄",
        layout="wide"
    )
    
    # Custom CSS for demo
    st.markdown("""
    <style>
    .demo-header {
        background: linear-gradient(90deg, #1f77b4, #ff7f0e);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .demo-section {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="demo-header">
        <h1>📄 PDF Processing Pipeline Demo</h1>
        <p>AI-Powered Document Processing for Dental Practice Valuation</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Overview
    st.markdown("""
    ## 🚀 New Features Overview
    
    The first pipeline has been enhanced with intelligent PDF processing capabilities:
    """)
    
    # Feature cards
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>🔍 Smart Document Detection</h3>
            <p>• Automatic classification of document types</p>
            <p>• Supports tax forms, P&L statements, clinical reports</p>
            <p>• Handles both digital and scanned PDFs</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>📊 Intelligent Data Extraction</h3>
            <p>• LLM-powered field extraction</p>
            <p>• Structured data output</p>
            <p>• Support for various tax form formats</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>👁️ OCR for Scanned Documents</h3>
            <p>• Tesseract OCR integration</p>
            <p>• High-accuracy text extraction</p>
            <p>• Handles poor quality scans</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>🔄 Seamless Integration</h3>
            <p>• Works with existing CSV pipeline</p>
            <p>• Automatic JSON conversion</p>
            <p>• Download extracted data as CSV</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Supported Document Types
    st.markdown("## 📋 Supported Document Types")
    
    doc_types = {
        "Tax Returns": ["1120S", "1065", "Schedule C", "1040", "Other tax forms"],
        "Financial Statements": ["P&L Statements", "Income Statements", "Balance Sheets", "Cash Flow"],
        "Clinical Data": ["Procedure Reports", "Treatment Plans", "Service Records"],
        "Productivity Data": ["Employee Performance", "Time Tracking", "Revenue Reports"]
    }
    
    for category, types in doc_types.items():
        with st.expander(f"📄 {category}", expanded=True):
            for doc_type in types:
                st.markdown(f"• {doc_type}")
    
    # Demo Workflow
    st.markdown("## 🔄 Demo Workflow")
    
    st.markdown("""
    <div class="demo-section">
        <h4>Step 1: Upload PDF Documents</h4>
        <p>Users can now upload PDF files in the "Raw → JSON" tab. The system supports both CSV and PDF uploads.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="demo-section">
        <h4>Step 2: AI Document Processing</h4>
        <p>The system automatically detects document type and extracts structured data using Google Gemini LLM.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="demo-section">
        <h4>Step 3: Data Conversion</h4>
        <p>Extracted data is converted to the standardized JSON format for valuation analysis.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sample Data Preview
    st.markdown("## 📊 Sample Extracted Data Preview")
    
    # Simulate extracted data
    sample_tax_data = pd.DataFrame({
        "business_name": ["Roselle Dental Center"],
        "tax_year": ["2022"],
        "form_type": ["1120S"],
        "gross_receipts": [865926],
        "total_revenue": [865926],
        "net_income": [28265],
        "salaries_wages": [334769],
        "rent_expense": [64347],
        "insurance": [175424],
        "professional_fees": [175424],
        "depreciation": [1373],
        "interest_expense": [0],
        "total_expenses": [837661]
    })
    
    sample_pnl_data = pd.DataFrame({
        "business_name": ["Roselle Dental Center"],
        "period": ["Monthly"],
        "date_range": ["Jan 2022 - Dec 2022"],
        "total_revenue": [865926],
        "gross_revenue": [865926],
        "net_revenue": [865926],
        "salaries_wages": [334769],
        "rent_expense": [64347],
        "insurance": [175424],
        "professional_fees": [175424],
        "depreciation": [1373],
        "interest_expense": [0],
        "total_expenses": [837661],
        "net_income": [28265]
    })
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📋 Tax Return Data**")
        st.dataframe(sample_tax_data, use_container_width=True)
    
    with col2:
        st.markdown("**📊 P&L Statement Data**")
        st.dataframe(sample_pnl_data, use_container_width=True)
    
    # Technical Architecture
    st.markdown("## 🏗️ Technical Architecture")
    
    st.markdown("""
    ### PDF Processing Pipeline
    
    1. **Document Upload**: Streamlit file uploader
    2. **Text Extraction**: PyMuPDF + Tesseract OCR
    3. **Document Classification**: Google Gemini LLM
    4. **Data Extraction**: LLM-powered field extraction
    5. **Data Structuring**: Pandas DataFrame conversion
    6. **JSON Conversion**: Integration with existing pipeline
    """)
    
    # Benefits
    st.markdown("## 🎯 Key Benefits")
    
    benefits = [
        "🚀 **Faster Processing**: No manual data entry required",
        "📈 **Higher Accuracy**: AI-powered extraction reduces errors",
        "🔄 **Flexible Input**: Handles various document formats",
        "💼 **Professional Workflow**: Streamlined data processing",
        "🔒 **Secure Processing**: Local OCR + cloud LLM",
        "📊 **Structured Output**: Consistent data format"
    ]
    
    for benefit in benefits:
        st.markdown(benefit)
    
    # Next Steps
    st.markdown("## 🚀 Next Steps")
    
    st.markdown("""
    To try the new PDF processing features:
    
    1. **Start the application**: `streamlit run login.py`
    2. **Navigate to Dashboard**: Login with demo credentials
    3. **Go to Raw → JSON tab**: Select "PDF" as file type
    4. **Upload PDF documents**: Try the sample PDF files
    5. **Watch AI processing**: See the extraction in action
    6. **Download results**: Get structured CSV data
    """)
    
    # Demo credentials reminder
    st.info("""
    **Demo Credentials:**
    - Username: `demo_user`
    - Password: `demo123`
    """)

if __name__ == "__main__":
    demo_pdf_features()
