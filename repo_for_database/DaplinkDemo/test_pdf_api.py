#!/usr/bin/env python3
"""
Test script to verify PDF processor API connection
"""

import streamlit as st
from pdf_processor import get_pdf_processor
import google.generativeai as genai

def test_api_connection():
    """Test if the API key is working"""
    print("🧪 Testing Google Gemini API connection...")
    
    try:
        # Test basic API connection
        processor = get_pdf_processor()
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # Simple test prompt
        response = model.generate_content("Hello, this is a test. Please respond with 'API connection successful!'")
        
        if "API connection successful" in response.text:
            print("✅ API connection successful!")
            return True
        else:
            print(f"⚠️ API responded but not as expected: {response.text}")
            return True  # Still working, just different response
            
    except Exception as e:
        print(f"❌ API connection failed: {e}")
        return False

def test_document_classification():
    """Test document classification functionality"""
    print("\n🧪 Testing document classification...")
    
    try:
        processor = get_pdf_processor()
        
        # Test with a simple text
        test_text = """
        This is a sample tax return document.
        Form 1120S
        Business Name: Test Dental Practice
        Tax Year: 2022
        Gross Receipts: $500,000
        """
        
        doc_type = processor.classify_document_type(test_text)
        print(f"✅ Document classified as: {doc_type}")
        return True
        
    except Exception as e:
        print(f"❌ Document classification failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing PDF processor API functionality...\n")
    
    tests = [
        test_api_connection,
        test_document_classification
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All API tests passed! PDF processing should work correctly.")
        print("\n🚀 You can now test PDF upload in the application.")
    else:
        print("⚠️ Some API tests failed. Please check the configuration.")
    
    return passed == total

if __name__ == "__main__":
    main()
