@echo off
echo Installing dependencies...
pip install -r requirements.txt
echo.
echo Starting Screen Recorder...
python screen_recorder.py
pause