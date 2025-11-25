@echo off
echo 🍎 Starting Packaged Food Quality Checker...
echo.
echo 📋 Make sure you have:
echo    - Python installed
echo    - Dependencies installed (pip install -r requirements.txt)
echo    - OpenAI API key in .env file
echo    - Tesseract OCR installed
echo.
echo 🚀 Launching application...
echo.
streamlit run app.py
pause
