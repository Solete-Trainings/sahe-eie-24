@echo off
cd /d "%~dp0"
echo Starting InstruPulse X...
where python >nul 2>nul
if errorlevel 1 goto usepy
python app.py
goto done
:usepy
py -3 app.py
:done
pause
