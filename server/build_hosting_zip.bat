@echo off
chcp 65001 >nul
cd /d "%~dp0.."
set PYTHONIOENCODING=utf8
call "%~dp0find_python.bat" || (pause & exit /b 1)
"%PY%" server\build_zip.py
if errorlevel 1 (echo Loi khi tao zip & pause & exit /b 1)
explorer dist
pause
