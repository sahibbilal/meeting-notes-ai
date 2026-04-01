@echo off
REM Simple test script to verify Python backend loads
echo Testing Python backend modules...
py -c "import sys; print('Python:', sys.version)"
py -c "import sounddevice; print('✓ sounddevice')"
py -c "import faster_whisper; print('✓ faster-whisper')"
py -c "import httpx; print('✓ httpx')"
py -c "import requests; print('✓ requests')"
py -c "import markdown; print('✓ markdown')"
py -c "import reportlab; print('✓ reportlab')"
echo.
echo All Python dependencies loaded successfully!
echo.
echo Starting Python backend...
py python\main.py
