@echo off
cd /d "%~dp0.."
call "%~dp0find_python.bat" || exit /b 1
powershell -NoProfile -WindowStyle Hidden -Command "Start-Process -FilePath '%PY%' -ArgumentList 'server.py --no-browser' -WorkingDirectory '%~dp0..' -WindowStyle Hidden"
