@echo off
REM GDELT 2015-2020 news-aggregate backfill (RESEARCH_RULES.md v6). Started by Task Scheduler at logon and every 30 minutes.
REM Safe to start any time: a second copy exits at once; it resumes where it stopped and finishes by writing data\gdelt\COMPLETE.json.
cd /d "%~dp0"
if exist data\gdelt\COMPLETE.json exit /b 0
"C:\Users\USER\AppData\Local\Programs\Python\Python312\python.exe" scripts\gdelt_stream_reduce.py 20150218 20201231 >> data\gdelt\run_stdout.log 2>> data\gdelt\run_stderr.log
