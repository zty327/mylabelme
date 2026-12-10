@echo off
setlocal
set "PY=C:\Program Files\Python312\python.exe"
cd /d "%~dp0labelme-main"
"%PY%" -m labelme %*
if errorlevel 1 (
  echo.
  echo Failed to launch labelme. Check the Python path above.
  pause
)
