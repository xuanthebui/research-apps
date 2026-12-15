@echo off
title Go Bo Tu Dong Bat Server Cung Windows
chcp 65001 >nul
cd /d "%~dp0.."
call "%~dp0find_python.bat" || (pause & exit /b 1)

echo =====================================================================
echo   GO BO AUTO-START CUNG WINDOWS
echo =====================================================================
echo.

"%PY%" server.py --uninstall-startup

echo.
set /p STOP="Ban co muon tat luon server dang chay hien tai khong? (Y/N): "
if /i "%STOP%"=="Y" (
    echo.
    "%PY%" server.py --stop
)

echo.
pause
