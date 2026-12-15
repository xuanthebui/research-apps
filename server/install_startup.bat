@echo off
title Cai Dat Tu Dong Bat Server Cung Windows (Startup)
chcp 65001 >nul
cd /d "%~dp0.."
call "%~dp0find_python.bat" || (pause & exit /b 1)

echo =====================================================================
echo   CAI DAT AUTO-START CUNG WINDOWS CHO WEB SERVER NOI BO
echo =====================================================================
echo.

"%PY%" server.py --install-startup

echo.
pause
