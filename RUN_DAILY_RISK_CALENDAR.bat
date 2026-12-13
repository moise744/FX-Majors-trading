@echo off
REM Daily risk calendar (Review 3 step 2): the next 7 days of measured risk windows -> reports\daily\RISK_CALENDAR_<date>.md
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
"C:\Users\USER\AppData\Local\Programs\Python\Python312\python.exe" scripts\daily_risk_calendar.py >> reports\daily\risk_calendar_console.log 2>&1
