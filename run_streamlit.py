#!/usr/bin/env python3
"""
Streamlit runner for the Multi-Agent Chat System GUI
Aligned with updated codebase
"""

import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import streamlit
        import pandas
        import numpy
        return True
    except ImportError as e:
        print(f"Missing dependency: {e}")
        print("\nInstalling required packages...")
        try:
            # Install from requirements files
            requirements_files = ["requirements.txt", "requirements_streamlit.txt"]
            for req_file in requirements_files:
                if os.path.exists(req_file):
                    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_file])
            return True
        except subprocess.CalledProcessError:
            print("Failed to install dependencies. Please install manually:")
            print("pip install streamlit pandas numpy python-dateutil")
            return False

def main():
    """Main function to run Streamlit app"""
    if not check_dependencies():
        sys.exit(1)
    
    # Run Streamlit app
    app_path = Path(__file__).parent / "app.py"
    subprocess.run(["streamlit", "run", str(app_path)])

if __name__ == "__main__":
    main()