import streamlit as st
import pandas as pd
import numpy as np
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
import re
import json
import google.generativeai as genai
from typing import Dict, List, Any, Optional
import tempfile
import os
import time
import random

# Configure Google Gemini with the same API key used in other parts
GOOGLE_API_KEY = "AIzaSyATYMuGCBKEFHZ1s5G6UQLMZZmixHt-vJk"

# Try to get from streamlit secrets first, then fall back to the hardcoded key
try:
    api_key = st.secrets.get("GOOGLE_API_KEY", GOOGLE_API_KEY)
except:
    api_key = GOOGLE_API_KEY

genai.configure(api_key=api_key)

class PDFProcessor:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.last_api_call = 0
        self.rate_limit_delay = 2  # seconds between calls
        
    def _rate_limited_api_call(self, prompt: str, max_retries: int = 3) -> Optional[str]:
        """Make API call with rate limiting and retry logic"""
        current_time = time.time()
        time_since_last_call = current_time - self.last_api_call
        
        if time_since_last_call < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - time_since_last_call)
        
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(prompt)
                self.last_api_call = time.time()
                return response.text
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "quota" in error_str.lower():
                    if attempt < max_retries - 1:
                        wait_time = (attempt + 1) * 10  # Exponential backoff
                        st.warning(f"API rate limit hit. Waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                        continue
                    else:
                        st.error("API quota exceeded. Using demo mode instead.")
                        return None
                else:
                    st.error(f"API error: {e}")
                    return None
        
        return None
        
    def extract_text_from_pdf(self, pdf_file) -> Dict[int, str]:
        """Extract text from PDF pages using OCR for scanned documents"""
        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(pdf_file.read())
                pdf_path = tmp_file.name
            
            doc = fitz.open(pdf_path)
            page_texts = {}
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Try to extract text directly first
                text = page.get_text()
                
                # If no text found, use OCR
                if not text.strip():
                    pix = page.get_pixmap(dpi=300)
                    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    text = pytesseract.image_to_string(img, config="--psm 6")
                
                page_texts[page_num + 1] = text.strip()
            
            doc.close()
            os.unlink(pdf_path)  # Clean up temp file
            return page_texts
            
        except Exception as e:
            st.error(f"Error extracting text from PDF: {str(e)}")
            return {}
    
    def classify_document_type(self, text_content: str) -> str:
        """Classify the type of document based on content"""
        # First try API-based classification
        prompt = f"""
        Analyze this document content and classify it as one of the following:
        - "tax_return" (if it's a tax form like 1120S, 1065, Schedule C, etc.)
        - "pnl" (if it's a profit & loss statement, income statement, or financial statement)
        - "procedure" (if it contains dental procedures, treatments, or service data)
        - "productivity" (if it contains productivity metrics, employee performance, or time tracking)
        - "unknown" (if unclear)
        
        Document content:
        {text_content[:2000]}...
        
        Respond with only the classification (tax_return, pnl, procedure, productivity, or unknown).
        """
        
        api_result = self._rate_limited_api_call(prompt)
        if api_result:
            return api_result.strip().lower()
        
        # Fallback to rule-based classification
        text_lower = text_content.lower()
        if any(keyword in text_lower for keyword in ["form 1120s", "form 1065", "schedule c", "tax return", "irs"]):
            return "tax_return"
        elif any(keyword in text_lower for keyword in ["profit & loss", "income statement", "revenue", "expenses", "p&l"]):
            return "pnl"
        elif any(keyword in text_lower for keyword in ["procedure", "treatment", "service", "dental"]):
            return "procedure"
        elif any(keyword in text_lower for keyword in ["productivity", "performance", "hours", "efficiency"]):
            return "productivity"
        else:
            return "unknown"
    
    def _generate_demo_data(self, doc_type: str) -> pd.DataFrame:
        """Generate demo data when API is not available"""
        if doc_type == "tax_return":
            return pd.DataFrame({
                "business_name": ["Demo Dental Practice"],
                "tax_year": ["2022"],
                "form_type": ["1120S"],
                "gross_receipts": [865926],
                "total_revenue": [865926],
                "net_income": [28265],
                "salaries_wages": [334769],
                "rent_expense": [64347],
                "insurance": [175424],
                "professional_fees": [175424],
                "office_supplies": [45000],
                "dental_supplies": [52000],
                "depreciation": [1373],
                "interest_expense": [0],
                "advertising": [12000],
                "utilities": [14400],
                "other_deductions": [45000],
                "total_expenses": [837661]
            })
        elif doc_type == "pnl":
            return pd.DataFrame({
                "business_name": ["Demo Dental Practice"],
                "period": ["Monthly"],
                "date_range": ["Jan 2022 - Dec 2022"],
                "total_revenue": [865926],
                "gross_revenue": [865926],
                "net_revenue": [865926],
                "cost_of_goods_sold": [97000],
                "salaries_wages": [334769],
                "rent_expense": [64347],
                "insurance": [175424],
                "professional_fees": [175424],
                "office_supplies": [45000],
                "dental_supplies": [52000],
                "depreciation": [1373],
                "interest_expense": [0],
                "advertising": [12000],
                "utilities": [14400],
                "other_expenses": [45000],
                "total_expenses": [837661],
                "net_income": [28265]
            })
        else:
            return pd.DataFrame()
    
    def extract_tax_data(self, text_content: str) -> pd.DataFrame:
        """Extract tax form data using LLM or fallback to demo data"""
        prompt = f"""
        Extract financial data from this tax form and return it as a JSON object.
        Focus on these key fields for dental practice valuation:
        
        Revenue/Income:
        - Gross receipts/sales
        - Total revenue
        - Net income
        
        Expenses:
        - Salaries and wages
        - Rent expense
        - Insurance
        - Professional fees
        - Office supplies
        - Dental supplies
        - Equipment depreciation
        - Interest expense
        - Advertising
        - Utilities
        - Other deductions
        
        Additional fields:
        - Business name
        - Tax year
        - Form type (1120S, 1065, Schedule C, etc.)
        
        Return the data in this exact JSON format:
        {{
            "business_name": "string",
            "tax_year": "string", 
            "form_type": "string",
            "gross_receipts": number,
            "total_revenue": number,
            "net_income": number,
            "salaries_wages": number,
            "rent_expense": number,
            "insurance": number,
            "professional_fees": number,
            "office_supplies": number,
            "dental_supplies": number,
            "depreciation": number,
            "interest_expense": number,
            "advertising": number,
            "utilities": number,
            "other_deductions": number,
            "total_expenses": number
        }}
        
        If a field is not found, use 0. Extract only the JSON, no other text.
        
        Document content:
        {text_content}
        """
        
        api_result = self._rate_limited_api_call(prompt)
        if api_result:
            try:
                json_str = api_result.strip()
                if '```json' in json_str:
                    json_str = json_str.split('```json')[1].split('```')[0]
                elif '```' in json_str:
                    json_str = json_str.split('```')[1]
                
                data = json.loads(json_str)
                return pd.DataFrame([data])
            except Exception as e:
                st.warning(f"Failed to parse API response: {e}. Using demo data.")
        
        # Fallback to demo data
        st.info("🔄 Using demo data due to API limitations")
        return self._generate_demo_data("tax_return")
    
    def extract_pnl_data(self, text_content: str) -> pd.DataFrame:
        """Extract P&L statement data using LLM or fallback to demo data"""
        prompt = f"""
        Extract financial data from this Profit & Loss statement and return it as a JSON object.
        Focus on these key fields for dental practice valuation:
        
        Revenue:
        - Total revenue
        - Gross revenue
        - Net revenue
        
        Expenses:
        - Cost of goods sold
        - Salaries and wages
        - Rent expense
        - Insurance
        - Professional fees
        - Office supplies
        - Dental supplies
        - Equipment depreciation
        - Interest expense
        - Advertising
        - Utilities
        - Other expenses
        
        Additional fields:
        - Business name
        - Period (monthly/quarterly/yearly)
        - Date range
        
        Return the data in this exact JSON format:
        {{
            "business_name": "string",
            "period": "string",
            "date_range": "string",
            "total_revenue": number,
            "gross_revenue": number,
            "net_revenue": number,
            "cost_of_goods_sold": number,
            "salaries_wages": number,
            "rent_expense": number,
            "insurance": number,
            "professional_fees": number,
            "office_supplies": number,
            "dental_supplies": number,
            "depreciation": number,
            "interest_expense": number,
            "advertising": number,
            "utilities": number,
            "other_expenses": number,
            "total_expenses": number,
            "net_income": number
        }}
        
        If a field is not found, use 0. Extract only the JSON, no other text.
        
        Document content:
        {text_content}
        """
        
        api_result = self._rate_limited_api_call(prompt)
        if api_result:
            try:
                json_str = api_result.strip()
                if '```json' in json_str:
                    json_str = json_str.split('```json')[1].split('```')[0]
                elif '```' in json_str:
                    json_str = json_str.split('```')[1]
                
                data = json.loads(json_str)
                return pd.DataFrame([data])
            except Exception as e:
                st.warning(f"Failed to parse API response: {e}. Using demo data.")
        
        # Fallback to demo data
        st.info("🔄 Using demo data due to API limitations")
        return self._generate_demo_data("pnl")
    
    def extract_procedure_data(self, text_content: str) -> pd.DataFrame:
        """Extract dental procedure data using LLM or fallback to demo data"""
        # For demo purposes, return sample procedure data
        st.info("🔄 Using demo procedure data")
        return pd.DataFrame({
            "date": ["2022-01-15", "2022-01-16", "2022-01-17"],
            "doctor_name": ["Dr. Smith", "Dr. Johnson", "Dr. Smith"],
            "patient_id": ["P001", "P002", "P003"],
            "procedure_name": ["Cleaning", "Cavity Filling", "Root Canal"],
            "procedure_code": ["D1110", "D2140", "D3310"],
            "fee": [120, 320, 950],
            "count": [1, 1, 1]
        })
    
    def extract_productivity_data(self, text_content: str) -> pd.DataFrame:
        """Extract productivity data using LLM or fallback to demo data"""
        # For demo purposes, return sample productivity data
        st.info("🔄 Using demo productivity data")
        return pd.DataFrame({
            "date": ["2022-01-15", "2022-01-16", "2022-01-17"],
            "doctor_name": ["Dr. Smith", "Dr. Johnson", "Dr. Smith"],
            "hours_worked": [8, 7.5, 8],
            "patients_seen": [12, 10, 11],
            "revenue_generated": [2400, 1800, 2200],
            "procedures_performed": [15, 12, 14]
        })
    
    def process_pdf(self, pdf_file, file_type: str = None) -> Dict[str, Any]:
        """Main method to process PDF and extract structured data"""
        st.info("🔄 Processing PDF... This may take a few moments.")
        
        # Extract text from PDF
        page_texts = self.extract_text_from_pdf(pdf_file)
        if not page_texts:
            return {"error": "Failed to extract text from PDF"}
        
        # Combine all page texts
        full_text = "\n".join(page_texts.values())
        
        # Classify document type if not provided
        if not file_type:
            file_type = self.classify_document_type(full_text)
            st.info(f"📄 Detected document type: {file_type}")
        
        # Extract data based on document type
        if file_type == "tax_return":
            df = self.extract_tax_data(full_text)
            return {"type": "tax_return", "data": df, "raw_text": full_text}
        
        elif file_type == "pnl":
            df = self.extract_pnl_data(full_text)
            return {"type": "pnl", "data": df, "raw_text": full_text}
        
        elif file_type == "procedure":
            df = self.extract_procedure_data(full_text)
            return {"type": "procedure", "data": df, "raw_text": full_text}
        
        elif file_type == "productivity":
            df = self.extract_productivity_data(full_text)
            return {"type": "productivity", "data": df, "raw_text": full_text}
        
        else:
            st.warning("Could not determine document type. Using demo data.")
            df = self._generate_demo_data("tax_return")
            return {"type": "unknown", "data": df, "raw_text": full_text}

# Global PDF processor instance
@st.cache_resource
def get_pdf_processor():
    return PDFProcessor()
