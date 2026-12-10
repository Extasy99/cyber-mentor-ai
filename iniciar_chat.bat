@echo off
title CyberMentor AI — Linear Studio
cd /d "C:\Users\Administrator\.gemini\antigravity\scratch\cyber-mentor-ai"

echo =======================================================
echo   Iniciando CyberMentor AI Studio (FastAPI + RTX 4060)
echo =======================================================
echo.

REM 1. Garante que o motor Ollama esteja rodando em segundo plano
powershell -NoProfile -Command "try { Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/version' -TimeoutSec 2 | Out-Null } catch { Start-Process -FilePath 'C:\Users\Administrator\AppData\Local\Programs\Ollama\ollama.exe' -ArgumentList 'serve' -WindowStyle Hidden; Start-Sleep -Seconds 3 }"

echo [OK] Motor Ollama pronto!
echo [INFO] Abrindo CyberMentor AI Studio em http://127.0.0.1:8000 ...
echo (Mantenha esta janela aberta enquanto estuda; feche quando terminar.)
echo.

REM Abre o navegador automaticamente apos 2 segundos
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8000"

"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Links\uv.exe" run python -m cyber_mentor.server
pause
