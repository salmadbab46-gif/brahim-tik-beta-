@echo off
title Test Video Download
cd /d "%~dp0"
echo.
echo Testing yt-dlp direct download from YouTube...
echo.

python -m yt_dlp "ytsearch1:horror dark forest ambiance" ^
  -f "bestvideo[height<=720][ext=mp4]/best[height<=720]/best" ^
  -o "assets\yt_videos\yt_test.%%(ext)s" ^
  --no-playlist --no-part --no-warnings ^
  --match-filter "duration < 600"

echo.
if exist "assets\yt_videos\yt_test.*" (
    echo SUCCESS: Video downloaded!
    dir assets\yt_videos\yt_test.*
) else (
    echo FAILED: No video downloaded.
    echo yt-dlp may need a browser cookie. Try adding Pexels key to .env instead.
)
echo.
pause
