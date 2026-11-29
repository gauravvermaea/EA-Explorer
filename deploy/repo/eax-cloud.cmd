@echo off
rem eax-cloud from Command Prompt: the same as eax-cloud.ps1 (Release 14.10, D995)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0eax-cloud.ps1" %*
exit /b %ERRORLEVEL%
