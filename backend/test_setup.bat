@echo off
echo Testing Tamil ↔ English Translator Backend Setup...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo Python found. Running setup test...
echo.

REM Run the test script
python test_setup.py

echo.
echo Test completed. Check the output above for results.
pause
