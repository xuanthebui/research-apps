@echo off
rem Dat bien PY = duong dan day du python.exe (PATH -> py launcher -> thu muc cai mac dinh).
set "PY="
for /f "delims=" %%P in ('where python.exe 2^>nul') do if not defined PY set "PY=%%P"
if not defined PY for /f "delims=" %%P in ('py -3 -c "import sys;print(sys.executable)" 2^>nul') do set "PY=%%P"
if not defined PY for /d %%D in ("%LOCALAPPDATA%\Python\pythoncore-*" "%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%~D\python.exe" set "PY=%%~D\python.exe"
if defined PY exit /b 0
echo [LOI] Khong tim thay Python. Cai Python hoac them vao PATH.
exit /b 1
