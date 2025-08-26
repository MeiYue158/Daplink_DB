#!/usr/bin/env python3
"""
Run Authentication System Application
"""

import streamlit.web.cli as stcli
import sys
import os

if __name__ == '__main__':
    # Set working directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Run authentication system
    sys.argv = ["streamlit", "run", "pages/3_🔐_Auth_System.py", "--server.port", "8501", "--server.headless", "false"]
    sys.exit(stcli.main())
