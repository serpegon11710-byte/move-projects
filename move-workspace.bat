@echo off
REM Double-click launcher — forwards arguments to move-workspace.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0move-workspace.ps1" %*
exit /b %ERRORLEVEL%
