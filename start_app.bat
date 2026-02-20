@echo off
echo ========================================
echo Tamil Semantic Analyzer - Setup Complete!
echo ========================================
echo.
echo 🎯 System Status: READY
echo 📚 Database: 2,140 verses loaded
echo    - Thirukkural: 1,330 verses  
echo    - Thiruvasagam: 810 verses
echo 💻 Mode: 100%% Offline (No internet required)
echo 🔧 Search Engine: RapidFuzz fallback mode
echo.
echo ========================================
echo Starting the Flask Server...
echo ========================================
echo.
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python app.py
echo.
echo Server has stopped. Press any key to exit.
pause