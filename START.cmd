@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 goto launcher
python -B -X utf8 Start.py
goto end
:launcher
py -3 -B -X utf8 Start.py
:end
pause
