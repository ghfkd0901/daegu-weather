@echo off
chcp 65001 > nul
cd /d "%~dp0"
rem 인증키를 여기 적어도 됩니다 (이 경우 이 파일은 GitHub에 올리지 마세요)
rem set KMA_API_KEY=여기에_인증키
python collect.py
echo.
pause
