@echo off
cd /d "%~dp0"
start "" ".venv\Scripts\pythonw.exe" rained_visualiser.py %*
