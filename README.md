# 🎬 Gerenciador de Filmes - Cloud Application

## 👥 Integrantes da Dupla
- **Nome do Integrante 1**: [Eveline Pereira Santiago - 514019]
- **Nome do Integrante 2**: [Maria Gabrielle de Oliveira Peixoto - 514617]

## 📖 Descrição da Aplicação

O **Gerenciador de Filmes** é uma aplicação web completa desenvolvida com arquitetura moderna e separação clara entre frontend e backend. A aplicação permite aos usuários:

### 🎯 Funcionalidades Principais
- ✅ **Cadastrar filmes** com informações essenciais (título, diretor, ano, categoria)
- ✅ **Visualizar catálogo** com interface responsiva e intuitiva
- ✅ **Buscar filmes** por título, diretor ou categoria (busca em tempo real)
- ✅ **Editar informações** de filmes existentes (modal dinâmico)
- ✅ **Excluir filmes** com confirmação de segurança (modal de confirmação)
- ✅ **Paginação** para navegação eficiente em grandes catálogos
- ✅ **Interface responsiva** que funciona em desktop e mobile
- ✅ **Feedback visual** com mensagens de sucesso e erro
- ✅ **Validação de dados** no frontend e backend
- ✅ **Estados de carregamento** com spinners animados

### 🔧 Funcionalidades Técnicas
- **API RESTful** com endpoints padronizados (GET, POST, PUT, DELETE)
- **Paginação server-side** para performance otimizada
- **Busca fuzzy** com filtros múltiplos (título, diretor, categoria)
- **Debounce** em buscas para reduzir requisições
- **Error handling** robusto com try/catch
- **CORS** configurado para comunicação cross-origin
- **Health check** endpoint para monitoramento
- **Logging** estruturado para debugging

### 🎨 Interface do Usuario
- **Design metálico premium** com efeitos glassmorphism
- **Gradientes metálicos** (#667eea → #764ba2 → #8b5cf6)
- **Blur effects** e transparências modernas
- **Experiência intuitiva** com feedback visual em tempo real
- **Paginação automática** para performance otimizada
- **Busca em tempo real** com debounce
- **Modais elegantes** para operações CRUD
- **Animações suaves** e transições CSS

## 🛠️ Tecnologias Utilizadas

### **Arquitetura**
- **Frontend**: Single Page Application (SPA) em JavaScript puro
- **Backend**: REST API em Python com Flask
- **Banco de Dados**: PostgreSQL com SQLAlchemy ORM
- **Containerização**: Docker + Docker Compose
- **Deployment**: AWS ECS + Fargate (Serverless containers)

### **Backend**
- **Linguagem**: Python 3.11
- **Framework**: Flask 2.3.3
- **ORM**: SQLAlchemy (Flask-SQLAlchemy)
- **CORS**: Flask-CORS para comunicação frontend/backend
- **Servidor**: Gunicorn para produção
- **Container**: Docker

### **Frontend**
- **Linguagens**: HTML5, CSS3, JavaScript (ES6+)
- **Design System**: Tema metálico com glassmorphism
- **Efeitos CSS**: Gradientes, blur effects, backdrop-filter
- **Ícones**: Font Awesome 6.0
- **Responsividade**: CSS Grid e Flexbox
- **Performance**: Debounce em buscas, lazy loading
- **Servidor**: Nginx (para servir arquivos estáticos)
- **Container**: Docker

### **Banco de Dados**
- **Sistema**: PostgreSQL 15
- **Serviço AWS**: Amazon RDS (Relational Database Service)
- **Estrutura do Modelo Movie**:
  - `id` (Integer, Primary Key)
  - `title` (String, Título do filme)
  - `year` (Integer, Ano de lançamento)
  - `category` (String, Categoria/Gênero)
  - `director` (String, Nome do diretor)
  - `created_at` (DateTime, Data de criação)
  - `updated_at` (DateTime, Data de atualização)
- **Características AWS RDS**: 
  - Backup automático
  - Multi-AZ para alta disponibilidade
  - Criptografia em repouso

### **Serviços AWS**
- **Amazon ECS (Elastic Container Service)**: Orquestração de containers
- **AWS Fargate**: Execução serverless de containers
- **Amazon ECR (Elastic Container Registry)**: Repositório de imagens Docker
- **Amazon RDS**: Banco de dados PostgreSQL gerenciado
- **Application Load Balancer (ALB)**: Balanceamento de carga
- **AWS Secrets Manager**: Gerenciamento seguro de credenciais
- **Amazon CloudWatch**: Monitoramento e logs
- **AWS VPC**: Rede virtual privada

### **CI/CD e DevOps**
- **GitHub Actions**: Pipeline de CI/CD automatizado
- **Docker**: Containerização da aplicação
- **Docker Compose**: Orquestração local de containers

## � Configuração do Ambiente Local

### **Pré-requisitos**
- Docker e Docker Compose instalados
- Git
- (Opcional) Python 3.11+ e Node.js para desenvolvimento

### **1. Clone do Repositório**
```bash
git clone https://github.com/evelinesantiago/nuvem20251.git
cd nuvem20251
```

### **2. Configuração do Backend**
```bash
# Navegar para o backend
cd backend

# Copiar arquivo de exemplo de variáveis de ambiente
cp .env.example .env

# Editar .env com suas configurações locais
# DATABASE_URL=postgresql://username:password@localhost:5432/moviesdb
```

### **3. Executar com Docker Compose**
```bash
# Voltar para a raiz do projeto
cd ..

# Subir todos os serviços (backend, frontend, banco)
docker-compose up -d

# Verificar logs
docker-compose logs -f
```

### **4. Acessar a Aplicação**
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000/api/movies
- **Health Check**: http://localhost:5000/api/health
- **Banco de Dados**: PostgreSQL na porta 5432

### **5. Comandos Docker Úteis**
```bash
# Visualizar logs em tempo real
docker compose logs -f

# Reconstruir containers após mudanças
docker compose up -d --build

# Parar todos os serviços
docker compose down

# Limpar cache e volumes (reset completo)
docker system prune -f
docker compose down -v

# Verificar status dos containers
docker compose ps

# Executar comandos no container backend
docker compose exec backend bash
```

### **Desenvolvimento Local (Opcional)**

#### Backend
```bash
cd backend

# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

# Instalar dependências
pip install -r requirements.txt

# Configurar banco PostgreSQL local
# Ajustar DATABASE_URL no .env

# Executar aplicação
python app.py
```

#### Frontend
```bash
cd frontend

# Servir arquivos com servidor HTTP simples
python -m http.server 8080
# ou
npx serve .
```

## 🔄 Pipeline de CI/CD

O projeto utiliza **GitHub Actions** para implementar um pipeline automatizado de integração e entrega contínua:

### **📋 Etapas do Pipeline**

#### **1. Teste (Test Stage)**
- **Trigger**: Push ou Pull Request para branches `main` ou `develop`
- **Ações**:
  - Checkout do código fonte
  - Configuração do ambiente Python 3.11
  - Instalação das dependências do backend
  - Execução de testes unitários (quando implementados)
  - Validação da sintaxe JavaScript do frontend
- **Finalidade**: Garantir qualidade do código antes da integração

#### **2. Build e Push (Build-and-Push Stage)**
- **Trigger**: Push para branch `main` (após sucesso nos testes)
- **Ações**:
  - Configuração das credenciais AWS
  - Login no Amazon ECR
  - Build das imagens Docker (backend e frontend)
  - Tag das imagens com SHA do commit e `latest`
  - Push das imagens para repositórios ECR
- **Finalidade**: Criar e versionar artefatos deployáveis

#### **3. Deploy (Deploy Stage)**
- **Trigger**: Sucesso no build (apenas branch `main`)
- **Ações**:
  - Configuração das credenciais AWS
  - Atualização das task definitions do ECS
  - Deploy forçado dos serviços ECS (backend e frontend)
  - Aguardo da estabilização dos serviços
  - Notificação de sucesso/falha
- **Finalidade**: Atualizar ambiente de produção automaticamente

