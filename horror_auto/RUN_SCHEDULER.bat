@echo off
title Horror Auto - Auto Scheduler (posts every 6 hours)
color 0A
echo.
echo  ============================================
echo   HORROR AUTO - Auto Scheduler Running
echo   Posts a new horror short every 6 hours
echo   Press CTRL+C to stop
echo  ============================================
echo.
cd /d "%~dp0"
python scheduler.py
pause
