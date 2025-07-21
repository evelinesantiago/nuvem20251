@echo off
echo ====================================
echo    Movie Manager - Status e Logs
echo ====================================
echo.

echo Status dos containers:
echo ----------------------
docker compose ps

echo.
echo Logs recentes (ultimas 50 linhas):
echo -----------------------------------
docker compose logs --tail=50

echo.
echo Para ver logs em tempo real, execute:
echo docker compose logs -f
echo.
pause
