@echo off
title Loan Utilization Tracker
echo.
echo  Starting Loan Utilization Tracker...
echo  Your browser will open automatically.
echo  Close this window to stop the server.
echo.
python server.py
if %errorlevel% neq 0 (
    echo.
    echo  ERROR: Python not found. Please install Python from https://python.org
    echo  Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
)
