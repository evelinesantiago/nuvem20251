#!/bin/bash

# Script de setup local para desenvolvimento

echo "🎬 Configurando Gerenciador de Filmes - Ambiente Local"

# Verificar se Docker está instalado
if ! command -v docker &> /dev/null; then
    echo "❌ Docker não está instalado. Por favor, instale o Docker primeiro."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose não está instalado. Por favor, instale o Docker Compose primeiro."
    exit 1
fi

echo "✅ Docker e Docker Compose encontrados"

# Criar arquivo .env do backend se não existir
if [ ! -f backend/.env ]; then
    echo "📝 Criando arquivo .env do backend..."
    cp backend/.env.example backend/.env
    echo "⚠️  Lembre-se de ajustar as variáveis no arquivo backend/.env se necessário"
fi

# Parar containers existentes
echo "🛑 Parando containers existentes (se houver)..."
docker-compose down 2>/dev/null

# Remover volumes antigos (opcional - descomente se necessário)
# echo "🗑️  Removendo volumes antigos..."
# docker-compose down -v

# Construir e executar containers
echo "🏗️  Construindo e iniciando containers..."
docker-compose up -d --build

# Aguardar serviços iniciarem
echo "⏳ Aguardando serviços iniciarem..."
sleep 10

# Verificar status dos containers
echo "📊 Status dos containers:"
docker-compose ps

# Verificar se a aplicação está respondendo
echo "🔍 Verificando se a aplicação está funcionando..."

# Testar backend
if curl -s http://localhost/api/health >/dev/null 2>&1; then
    echo "✅ Backend está respondendo"
else
    echo "❌ Backend não está respondendo. Verificando logs..."
    docker-compose logs backend
fi

# Testar frontend
if curl -s http://localhost >/dev/null 2>&1; then
    echo "✅ Frontend está respondendo"
else
    echo "❌ Frontend não está respondendo. Verificando logs..."
    docker-compose logs frontend
fi

echo ""
echo "🎉 Setup concluído!"
echo "📱 Frontend: http://localhost"
echo "🔌 API: http://localhost/api/movies"
echo "❤️  Health: http://localhost/api/health"
echo ""
echo "Para parar os serviços: docker-compose down"
echo "Para ver logs: docker-compose logs -f"
