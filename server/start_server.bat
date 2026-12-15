@echo off
title App Specs Portal - Mang Noi Bo Cong Ty (LAN)
chcp 65001 >nul
cd /d "%~dp0.."
call "%~dp0find_python.bat" || (pause & exit /b 1)

echo =====================================================================
echo   KHO RESEARCH & DAC TA APP - WEB SERVER NOI BO CONG TY (LAN)
echo =====================================================================
echo.

"%PY%" server.py %*
if errorlevel 1 (
    echo.
    echo [LOI] Khong the chay server. Vui long kiem tra Python da duoc cai dat.
    pause
)
