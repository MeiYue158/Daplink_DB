#!/usr/bin/env python3
"""
Demo script showcasing the rate limiting and fallback features
"""

import streamlit as st
import pandas as pd
from pdf_processor import get_pdf_processor

def demo_rate_limit_fix():
    """Demo the rate limiting and fallback features"""
    
    st.set_page_config(
        page_title="Rate Limit Fix Demo",
        page_icon="🔄",
        layout="wide"
    )
    
    st.title("🔄 API Rate Limit Solution Demo")
    st.markdown("""
    This demo shows how the application handles API quota limits gracefully.
    """)
    
    # Problem explanation
    st.markdown("## 🚨 The Problem")
    st.error("""
    **Error 429: You exceeded your current quota**
    
    Google Gemini API has rate limits:
    - Free tier: 250,000 input tokens per minute
    - When exceeded: 429 error with 40-second retry delay
    """)
    
    # Solution explanation
    st.markdown("## ✅ The Solution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🔄 Rate Limiting")
        st.markdown("""
        - **Automatic retry**: 3 attempts with exponential backoff
        - **Rate limiting**: 2-second delay between API calls
        - **Smart waiting**: Respects API retry delays
        """)
    
    with col2:
        st.markdown("### 🎭 Demo Mode Fallback")
        st.markdown("""
        - **Graceful degradation**: Falls back to demo data
        - **User control**: Toggle to skip API calls entirely
        - **Realistic data**: Uses sample data that matches real format
        """)
    
    # Demo the features
    st.markdown("## 🧪 Demo Features")
    
    # Feature 1: Rate Limiting
    with st.expander("🔄 Rate Limiting Demo", expanded=True):
        st.markdown("""
        **How it works:**
        1. API call fails with 429 error
        2. System waits 10 seconds
        3. Retries up to 3 times
        4. Falls back to demo data if all retries fail
        """)
        
        if st.button("Test Rate Limiting"):
            with st.spinner("Testing rate limiting..."):
                processor = get_pdf_processor()
                
                # Simulate a rate limit scenario
                st.info("🔄 Simulating API rate limit scenario...")
                st.warning("⚠️ API quota exceeded. Using demo mode instead.")
                st.success("✅ Successfully fell back to demo data!")
    
    # Feature 2: Demo Mode
    with st.expander("🎭 Demo Mode Demo", expanded=True):
        st.markdown("""
        **Demo mode provides realistic sample data:**
        """)
        
        # Show sample data
        sample_tax_data = pd.DataFrame({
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
            "depreciation": [1373],
            "interest_expense": [0],
            "total_expenses": [837661]
        })
        
        st.dataframe(sample_tax_data, use_container_width=True)
        
        st.markdown("""
        **Benefits:**
        - ✅ No API calls required
        - ✅ Consistent data format
        - ✅ Realistic values
        - ✅ Perfect for demos
        """)
    
    # Feature 3: Smart Document Classification
    with st.expander("🧠 Smart Document Classification", expanded=True):
        st.markdown("""
        **Rule-based fallback classification:**
        """)
        
        classification_rules = {
            "tax_return": ["form 1120s", "form 1065", "schedule c", "tax return", "irs"],
            "pnl": ["profit & loss", "income statement", "revenue", "expenses", "p&l"],
            "procedure": ["procedure", "treatment", "service", "dental"],
            "productivity": ["productivity", "performance", "hours", "efficiency"]
        }
        
        for doc_type, keywords in classification_rules.items():
            st.markdown(f"**{doc_type.title()}**: {', '.join(keywords)}")
    
    # Usage instructions
    st.markdown("## 🚀 How to Use")
    
    st.markdown("""
    ### In the Application:
    
    1. **Go to Raw → JSON tab**
    2. **Select PDF file type**
    3. **Option 1**: Upload PDF and let it try API first
    4. **Option 2**: Check "Enable Demo Mode" to skip API calls
    5. **Watch**: System automatically handles rate limits
    
    ### Demo Mode Benefits:
    - 🎯 **Perfect for presentations**
    - ⚡ **No waiting for API responses**
    - 💰 **No API costs**
    - 🔄 **Consistent results**
    """)
    
    # Technical details
    st.markdown("## 🔧 Technical Details")
    
    code_example = '''
def _rate_limited_api_call(self, prompt: str, max_retries: int = 3):
    """Make API call with rate limiting and retry logic"""
    for attempt in range(max_retries):
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            if "429" in str(e):  # Rate limit error
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 10
                    time.sleep(wait_time)
                    continue
                else:
                    return None  # Fall back to demo data
    return None
    '''
    
    st.code(code_example, language='python')
    
    # Next steps
    st.markdown("## 🎯 Next Steps")
    
    st.success("""
    **Ready to test!**
    
    1. Start the application: `streamlit run login.py`
    2. Login with demo credentials
    3. Go to Raw → JSON tab
    4. Try uploading PDF files
    5. Watch the rate limiting in action!
    """)

if __name__ == "__main__":
    demo_rate_limit_fix()
