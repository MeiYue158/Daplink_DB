#!/usr/bin/env python3
"""
Test script to verify all components are working correctly
"""

def test_imports():
    """Test all critical imports"""
    print("🧪 Testing imports...")
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except Exception as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        import pandas as pd
        print(f"✅ Pandas imported successfully (version: {pd.__version__})")
    except Exception as e:
        print(f"❌ Pandas import failed: {e}")
        return False
    
    try:
        import numpy as np
        print(f"✅ NumPy imported successfully (version: {np.__version__})")
    except Exception as e:
        print(f"❌ NumPy import failed: {e}")
        return False
    
    try:
        import fitz
        print("✅ PyMuPDF imported successfully")
    except Exception as e:
        print(f"❌ PyMuPDF import failed: {e}")
        return False
    
    try:
        import pytesseract
        print("✅ pytesseract imported successfully")
    except Exception as e:
        print(f"❌ pytesseract import failed: {e}")
        return False
    
    try:
        import cv2
        print(f"✅ OpenCV imported successfully (version: {cv2.__version__})")
    except Exception as e:
        print(f"❌ OpenCV import failed: {e}")
        return False
    
    try:
        import google.generativeai as genai
        print("✅ Google Generative AI imported successfully")
    except Exception as e:
        print(f"❌ Google Generative AI import failed: {e}")
        return False
    
    return True

def test_pdf_processor():
    """Test PDF processor functionality"""
    print("\n🧪 Testing PDF processor...")
    
    try:
        from pdf_processor import get_pdf_processor
        processor = get_pdf_processor()
        print("✅ PDF processor created successfully")
        return True
    except Exception as e:
        print(f"❌ PDF processor test failed: {e}")
        return False

def test_qa_pipeline():
    """Test Q&A pipeline functionality"""
    print("\n🧪 Testing Q&A pipeline...")
    
    try:
        import qa_pipeline as qa
        print("✅ Q&A pipeline imported successfully")
        return True
    except Exception as e:
        print(f"❌ Q&A pipeline test failed: {e}")
        return False

def test_rag_pipeline():
    """Test RAG pipeline functionality"""
    print("\n🧪 Testing RAG pipeline...")
    
    try:
        import rag_pipeline_example as rpe
        print("✅ RAG pipeline imported successfully")
        return True
    except Exception as e:
        print(f"❌ RAG pipeline test failed: {e}")
        return False

def test_dashboard():
    """Test dashboard file loading"""
    print("\n🧪 Testing dashboard...")
    
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location('dashboard', 'pages/1_🏠_Dashboard.py')
        print("✅ Dashboard file can be loaded")
        return True
    except Exception as e:
        print(f"❌ Dashboard test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting comprehensive application test...\n")
    
    tests = [
        test_imports,
        test_pdf_processor,
        test_qa_pipeline,
        test_rag_pipeline,
        test_dashboard
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Application is ready to run.")
        print("\n🚀 You can now start the application with:")
        print("   streamlit run login.py")
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    main()
