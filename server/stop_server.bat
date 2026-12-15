@echo off
title Dung Web Server Noi Bo (Port 8899)
chcp 65001 >nul
cd /d "%~dp0.."
call "%~dp0find_python.bat" || (pause & exit /b 1)

echo =====================================================================
echo   DUNG WEB SERVER NOI BO CONG TY
echo =====================================================================
echo.

"%PY%" server.py --stop

echo.
pause
