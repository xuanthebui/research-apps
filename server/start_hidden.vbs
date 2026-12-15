' ==============================================================================
' Khởi động Web Server ngầm trong background (hoàn toàn không hiện cửa sổ)
' ==============================================================================
Option Explicit

Dim fso, scriptDir, WshShell
Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(fso.GetParentFolderName(WScript.ScriptFullName))

Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = scriptDir

' Chạy python server.py --background với style 0 (ẩn cửa sổ)
WshShell.Run "cmd /c server\start_background.bat", 0, False
