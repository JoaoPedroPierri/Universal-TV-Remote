@echo off
cd /d "%~dp0"
set "PY=python"
where python >nul 2>&1
if errorlevel 1 (
  if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
  )
)
echo A iniciar servidor LG webOS TV + DLNA...
"%PY%" server.py
pause
