@echo off
title CyberMentor AI - Iniciando...
cd /d "C:\Users\Administrator\.gemini\antigravity\scratch\cyber-mentor-ai"

echo ==================================================
echo   Iniciando CyberMentor AI (Ollama + RAG + Chat)
echo ==================================================
echo.

REM 1. Garante que o motor Ollama esteja rodando em segundo plano
powershell -NoProfile -Command "try { Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/version' -TimeoutSec 2 | Out-Null } catch { Start-Process -FilePath 'C:\Users\Administrator\AppData\Local\Programs\Ollama\ollama.exe' -ArgumentList 'serve' -WindowStyle Hidden; Start-Sleep -Seconds 3 }"

echo [OK] Motor Ollama pronto!
echo [INFO] Abrindo o Chat no navegador em http://localhost:8501 ...
echo (Mantenha esta janela preta aberta enquanto estiver usando o Chat; feche quando terminar.)
echo.

"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Links\uv.exe" run streamlit run src/cyber_mentor/app.py
pause
