@echo off
REM Forward capture of the FX Information Archive (RESEARCH_RULES.md v6 section 9). Runs every 15 minutes via Task Scheduler.
cd /d "%~dp0"
"C:\Users\USER\AppData\Local\Programs\Python\Python312\python.exe" scripts\collect_info.py >> data\archive\collector_console.log 2>&1
