@echo off
title Kiem Tra Trang Thai Web Server
chcp 65001 >nul
cd /d "%~dp0.."
call "%~dp0find_python.bat" || (pause & exit /b 1)

echo =====================================================================
echo   KIEM TRA TRANG THAI WEB SERVER NOI BO
echo =====================================================================
echo.

"%PY%" server.py --status
if %errorlevel% equ 0 (
    echo.
    echo [✓] Dang mo trinh duyet toi http://localhost:8899/research-apps/ ...
    start http://localhost:8899/research-apps/
) else (
    echo.
    echo Server chua chay. Ban co the click dup file start_server.bat de bat.
)

echo.
pause
