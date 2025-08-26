# 🦷 Dental Valuation Professional Suite

A comprehensive dental practice valuation platform that combines AI-powered document processing, automated report generation, and intelligent Q&A capabilities.

## 🚀 Features

### 📁 **Raw Data Processing Pipeline**
- **CSV Upload**: Upload structured CSV files for P&L, tax returns, procedures, and productivity data
- **PDF Processing**: Upload scanned or digital PDF documents with AI-powered extraction
  - Automatic document type detection (tax forms, P&L statements, clinical reports)
  - OCR support for scanned documents
  - LLM-powered data extraction and structuring
  - Support for various tax forms (1120S, 1065, Schedule C, etc.)

### 📊 **Report Generation Pipeline**
- Convert raw data to standardized JSON format
- Generate comprehensive valuation reports using RAG pipeline
- Professional report formatting with detailed analysis

### 💬 **Intelligent Q&A System**
- Ask detailed questions about clinic performance and valuation
- AI-powered responses with relevant data and visualizations
- Interactive charts and downloadable datasets
- Deep insights into SDE calculations and valuation methodology

### 🔐 **Professional Authentication**
- Secure login system with user management
- Multi-page application with seamless navigation
- User profile management and session handling

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Google Gemini API key (for PDF processing and Q&A)
- Tesseract OCR (for scanned PDF processing)

### Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd demo-daplink
```

2. **Install system dependencies (macOS)**
```bash
# Install Tesseract OCR
brew install tesseract

# Install Poppler (for PDF processing)
brew install poppler
```

3. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure API keys**
Create a `.streamlit/secrets.toml` file:
```toml
GOOGLE_API_KEY = "your-google-gemini-api-key"
```

## 🚀 Running the Application

### Option 1: Professional Mode (with Login)
```bash
streamlit run login.py
```

### Option 2: Demo Mode (skip login)
```bash
streamlit run main.py
```

### Option 3: Direct Dashboard Access
```bash
streamlit run pages/1_🏠_Dashboard.py
```

## 📋 Usage Guide

### 1. **Data Upload & Processing**

#### CSV Files
- Upload structured CSV files for each data type
- Use the "Load bundled sample raw data" button for demo data
- Supported formats:
  - P&L: `month, revenue, expenses...`
  - Tax Return: `category, amount`
  - Procedures: `service, count, revenue_per_proc`
  - Productivity: `doctor, role, service, count, revenue`

#### PDF Documents
- Upload scanned or digital PDF files
- AI automatically detects document type
- Supports:
  - Tax forms (1120S, 1065, Schedule C, etc.)
  - P&L statements and financial reports
  - Clinical procedure reports
  - Productivity and performance reports
- Extracted data can be downloaded as CSV

### 2. **Report Generation**
- Convert raw data to standardized JSON format
- Generate comprehensive valuation reports
- Professional formatting with detailed analysis

### 3. **Q&A System**
- Ask questions about clinic performance
- Get AI-powered responses with data and visualizations
- Example questions:
  - "What is the total revenue for the last 12 months?"
  - "How does Dr. Smith's productivity compare to other doctors?"
  - "What is the breakdown of procedures by service type?"
  - "Explain the SDE calculation methodology"

## 🏗️ Architecture

### File Structure
```
demo-daplink/
├── login.py                 # Authentication system
├── main.py                  # Main application entry point
├── pages/
│   ├── 1_🏠_Dashboard.py    # Main dashboard with all pipelines
│   └── 2_👤_Profile.py     # User profile management
├── pdf_processor.py         # PDF processing and AI extraction
├── qa_pipeline.py          # Q&A system and data conversion
├── rag_pipeline_example.py # Report generation pipeline
├── demo_raw/               # Sample CSV data
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

### Key Components

#### PDF Processor (`pdf_processor.py`)
- **OCR Integration**: Uses Tesseract for scanned document processing
- **LLM Extraction**: Google Gemini for intelligent data extraction
- **Document Classification**: Automatic detection of document types
- **Structured Output**: Converts unstructured PDFs to structured data

#### Q&A Pipeline (`qa_pipeline.py`)
- **Question Processing**: Analyzes user queries
- **Data Retrieval**: Finds relevant information from raw data
- **Visualization**: Generates charts and graphs
- **Response Generation**: Provides comprehensive answers with context

#### RAG Pipeline (`rag_pipeline_example.py`)
- **Report Generation**: Creates professional valuation reports
- **Template System**: Uses predefined report templates
- **AI Enhancement**: LLM-powered content generation

## 🔧 Configuration

### Environment Variables
- `GOOGLE_API_KEY`: Required for PDF processing and Q&A functionality
- `STREAMLIT_SERVER_PORT`: Custom port for Streamlit (default: 8501)

### Customization
- Modify `pdf_processor.py` to add support for new document types
- Update `qa_pipeline.py` to add new question types
- Customize report templates in `rag_pipeline_example.py`

## 🐛 Troubleshooting

### Common Issues

1. **PDF Processing Errors**
   - Ensure Tesseract OCR is installed
   - Check PDF file quality (scanned documents should be clear)
   - Verify Google API key is configured

2. **Import Errors**
   - Install all dependencies: `pip install -r requirements.txt`
   - Check Python version compatibility

3. **Authentication Issues**
   - Clear browser cache and cookies
   - Restart the application
   - Check database file permissions

### Performance Tips
- Use high-quality PDF scans for better OCR accuracy
- Limit PDF file sizes for faster processing
- Clear session state if experiencing memory issues

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is proprietary software. All rights reserved.

## 📞 Support

For technical support or questions, please contact the development team.

---

**Note**: This application requires a Google Gemini API key for full functionality. Demo mode is available for testing without API access.


