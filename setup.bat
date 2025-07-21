@echo off
REM Script de setup local para desenvolvimento (Windows)

echo 🎬 Configurando Gerenciador de Filmes - Ambiente Local

REM Verificar se Docker está instalado
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker não está instalado. Por favor, instale o Docker primeiro.
    pause
    exit /b 1
)

docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose não está instalado. Por favor, instale o Docker Compose primeiro.
    pause
    exit /b 1
)

echo ✅ Docker e Docker Compose encontrados

REM Criar arquivo .env do backend se não existir
if not exist backend\.env (
    echo 📝 Criando arquivo .env do backend...
    copy backend\.env.example backend\.env
    echo ⚠️  Lembre-se de ajustar as variáveis no arquivo backend\.env se necessário
)

REM Parar containers existentes
echo 🛑 Parando containers existentes (se houver)...
docker-compose down >nul 2>&1

REM Construir e executar containers
echo 🏗️  Construindo e iniciando containers...
docker-compose up -d --build

REM Aguardar serviços iniciarem
echo ⏳ Aguardando serviços iniciarem...
timeout /t 10 /nobreak >nul

REM Verificar status dos containers
echo 📊 Status dos containers:
docker-compose ps

echo.
echo 🎉 Setup concluído!
echo 📱 Frontend: http://localhost
echo 🔌 API: http://localhost/api/movies
echo ❤️  Health: http://localhost/api/health
echo.
echo Para parar os serviços: docker-compose down
echo Para ver logs: docker-compose logs -f
pause
