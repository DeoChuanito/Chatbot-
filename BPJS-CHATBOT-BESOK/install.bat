@echo off
cd /d %~dp0
echo [1/4] Installing Python dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 goto :err

echo [2/4] Pulling Ollama models...
"%LOCALAPPDATA%\Programs\Ollama\ollama.exe" pull qwen2.5:1.5b-instruct
"%LOCALAPPDATA%\Programs\Ollama\ollama.exe" pull nomic-embed-text
if errorlevel 1 goto :err

echo [3/4] Ingesting FAQ dataset...
python scripts\ingest_faq.py
if errorlevel 1 goto :err

echo [4/4] Done. Run start.bat to launch app.
pause
goto :eof

:err
echo Installation failed. Check errors above.
pause
exit /b 1
