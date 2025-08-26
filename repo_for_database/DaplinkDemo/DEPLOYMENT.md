# 🚀 Deployment Guide

## 📋 Prerequisites

Before deploying, ensure you have:
- Python 3.8+
- Git installed
- Google Gemini API key (optional, for full functionality)

## 🔧 Local Setup

### 1. Clone the Repository
```bash
git clone https://github.com/Amber1234568/DaplinkDemo.git
cd DaplinkDemo
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Keys (Optional)
Create a `.streamlit/secrets.toml` file:
```toml
GOOGLE_API_KEY = "your-google-gemini-api-key"
```

### 4. Run the Application
```bash
# Professional mode (with login)
streamlit run login.py

# Demo mode (skip login)
streamlit run main.py
```

## 🌐 GitHub Deployment

### 1. Initialize Git Repository
```bash
git init
git add .
git commit -m "Initial commit: Dental Valuation Professional Suite"
```

### 2. Connect to GitHub
```bash
git remote add origin https://github.com/Amber1234568/DaplinkDemo.git
git branch -M main
git push -u origin main
```

### 3. Update Repository
```bash
git add .
git commit -m "Update: Add new features"
git push
```

## ☁️ Streamlit Cloud Deployment

### 1. Connect to Streamlit Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click "New app"
4. Select your repository: `Amber1234568/DaplinkDemo`
5. Set main file path: `login.py`
6. Click "Deploy"

### 2. Configure Secrets
In Streamlit Cloud dashboard:
1. Go to your app settings
2. Add secrets:
```toml
GOOGLE_API_KEY = "your-google-gemini-api-key"
```

## 🔒 Security Considerations

### API Key Management
- Never commit API keys to Git
- Use environment variables or Streamlit secrets
- Rotate keys regularly

### Database Security
- SQLite database contains user data
- Consider using external database for production
- Implement proper authentication

## 📁 Project Structure

```
DaplinkDemo/
├── login.py                 # Authentication system
├── main.py                  # Main application entry point
├── pages/                   # Streamlit pages
│   ├── 1_🏠_Dashboard.py    # Main dashboard
│   └── 2_👤_Profile.py     # User profile
├── pdf_processor.py         # PDF processing engine
├── qa_pipeline.py          # Q&A system
├── rag_pipeline_example.py # Report generation
├── demo_raw/               # Sample data
├── requirements.txt        # Dependencies
├── README.md              # Documentation
└── .gitignore             # Git ignore rules
```

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   pip install -r requirements.txt --upgrade
   ```

2. **API Key Issues**
   - Check `.streamlit/secrets.toml` exists
   - Verify API key is valid
   - Use demo mode if API quota exceeded

3. **Port Conflicts**
   ```bash
   streamlit run login.py --server.port 8502
   ```

4. **Database Issues**
   - Delete `dental_valuation.db` to reset
   - Check file permissions

## 📞 Support

For issues or questions:
1. Check the README.md
2. Review error logs
3. Create GitHub issue
4. Contact development team

---

**Note**: This application requires a Google Gemini API key for full functionality. Demo mode is available for testing without API access.
