@echo off
title Horror Auto - Make Horror Video
color 0A
echo.
echo  ============================================
echo   HORROR AUTO - Generating Horror Video
echo  ============================================
echo.
cd /d "%~dp0"

rem Remove old test video so a fresh one is always made
if exist "output\videos\test_001.mp4" del /q "output\videos\test_001.mp4"

python test_video.py
echo.
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo  ERROR: Something went wrong. Check the output above.
) else (
    echo  Done! Video saved to: output\videos\test_001.mp4
)
echo.
pause
