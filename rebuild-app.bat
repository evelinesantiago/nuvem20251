@echo off
echo ====================================
echo   Movie Manager - Rebuild App
echo ====================================
echo.
echo Este script reconstroi a aplicacao do zero.
echo Use apenas quando fizer alteracoes no codigo.
echo.

echo [1/4] Parando servicos existentes...
docker compose down

echo.
echo [2/4] Removendo imagens antigas...
docker compose down --rmi local

echo.
echo [3/4] Reconstruindo e iniciando...
docker compose up -d --build

if %errorlevel% neq 0 (
    echo ❌ Erro ao reconstruir!
    pause
    exit /b 1
)

echo.
echo [4/4] Aguardando servicos ficarem prontos...
timeout /t 10 /nobreak >nul

echo.
echo ====================================
echo ✅ APLICACAO RECONSTRUIDA COM SUCESSO!
echo ====================================
echo.
echo 🌐 Acesse no navegador: http://localhost
echo.

REM Abrir automaticamente no navegador
start http://localhost

pause
