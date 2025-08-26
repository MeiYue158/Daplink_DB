#!/usr/bin/env python3
"""
Test script for PDF processor functionality
"""

import streamlit as st
import pandas as pd
from pdf_processor import get_pdf_processor
import os

def test_pdf_processing():
    """Test PDF processing with sample files"""
    
    st.title("🧪 PDF Processor Test")
    st.markdown("Testing PDF processing functionality with sample files")
    
    # Check if sample PDFs exist
    sample_pdfs = {
        "P&L Statement": "P&L 2022 (1).pdf",
        "Tax Return": "Roselle Dental Center_2022_Fed+IL_1120S (1).pdf"
    }
    
    available_pdfs = {}
    for name, filename in sample_pdfs.items():
        if os.path.exists(filename):
            available_pdfs[name] = filename
            st.success(f"✅ Found {name}: {filename}")
        else:
            st.warning(f"⚠️ Missing {name}: {filename}")
    
    if not available_pdfs:
        st.error("❌ No sample PDF files found. Please ensure the PDF files are in the current directory.")
        return
    
    # Test PDF processing
    if st.button("🧪 Test PDF Processing"):
        pdf_processor = get_pdf_processor()
        
        for name, filename in available_pdfs.items():
            st.markdown(f"### Testing {name}")
            
            try:
                # Read the PDF file
                with open(filename, 'rb') as f:
                    # Simulate file upload
                    class MockUploadedFile:
                        def __init__(self, file_path):
                            self.file_path = file_path
                        
                        def read(self):
                            with open(self.file_path, 'rb') as f:
                                return f.read()
                        
                        @property
                        def name(self):
                            return os.path.basename(self.file_path)
                    
                    mock_file = MockUploadedFile(filename)
                    
                    # Process the PDF
                    with st.spinner(f"Processing {name}..."):
                        result = pdf_processor.process_pdf(mock_file)
                    
                    if "error" not in result:
                        st.success(f"✅ Successfully processed {name}")
                        
                        # Display results
                        if result["type"] == "tax_return":
                            st.markdown("**Extracted Tax Data:**")
                            st.dataframe(result["data"])
                        elif result["type"] == "pnl":
                            st.markdown("**Extracted P&L Data:**")
                            st.dataframe(result["data"])
                        else:
                            st.info(f"Document classified as: {result['type']}")
                            if not result["data"].empty:
                                st.dataframe(result["data"])
                        
                        # Show raw text preview
                        with st.expander("Raw Text Preview"):
                            st.text(result["raw_text"][:1000] + "..." if len(result["raw_text"]) > 1000 else result["raw_text"])
                    
                    else:
                        st.error(f"❌ Failed to process {name}: {result['error']}")
            
            except Exception as e:
                st.error(f"❌ Error testing {name}: {str(e)}")

if __name__ == "__main__":
    test_pdf_processing()
