@echo off
title Cho phep Windows Firewall - Port 8899
chcp 65001 >nul
cd /d "%~dp0.."

echo =====================================================================
echo   CAU HINH WINDOWS FIREWALL CHO WEB SERVER NOI BO CONG TY
echo =====================================================================
echo Dang them rule mo cong 8899 tren Windows Firewall...
echo.

netsh advfirewall firewall add rule name="App Specs Web Portal (Port 8899)" dir=in action=allow protocol=TCP localport=8899

if %errorlevel% equ 0 (
    echo.
    echo [THANH CONG] Da mo cong 8899 tren Windows Firewall!
    echo Dong nghiep va dien thoai trong mang noi bo cong ty (LAN/Wi-Fi) da co the truy cap.
) else (
    echo.
    echo [CHU Y] Khong the them firewall rule!
    echo Vui long click chuot phai vao file nay va chon "Run as administrator".
)
echo.
pause
