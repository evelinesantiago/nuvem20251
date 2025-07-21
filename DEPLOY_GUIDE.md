# 🚀 Guia de Deploy na AWS

Este documento fornece instruções detalhadas para fazer o deploy da aplicação na AWS.

## 📋 Pré-requisitos

### 1. Conta AWS
- Conta AWS ativa
- AWS CLI instalado e configurado
- Credenciais IAM com permissões adequadas

### 2. Ferramentas Necessárias
```bash
# AWS CLI
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Docker
# Instalar seguindo documentação oficial: https://docs.docker.com/get-docker/

# jq (para parsing JSON)
sudo apt-get install jq
```

### 3. Configurar AWS CLI
```bash
aws configure
# AWS Access Key ID: [Sua chave]
# AWS Secret Access Key: [Sua chave secreta]
# Default region name: us-east-1
# Default output format: json
```

## 🏗️ Configuração Inicial da Infraestrutura

### 1. Criar VPC e Subnets (Opcional - pode usar default)
```bash
# Se usar VPC customizada, criar VPC, subnets, internet gateway, etc.
# Para simplicidade, este guia usa VPC padrão
```

### 2. Criar Security Groups
```bash
# Security Group para ALB
aws ec2 create-security-group \
  --group-name movies-alb-sg \
  --description "Security group for Movies ALB" \
  --query 'GroupId' --output text

# Obter ID do security group criado
ALB_SG_ID=$(aws ec2 describe-security-groups \
  --group-names movies-alb-sg \
  --query 'SecurityGroups[0].GroupId' --output text)

# Permitir tráfego HTTP e HTTPS no ALB
aws ec2 authorize-security-group-ingress \
  --group-id $ALB_SG_ID \
  --protocol tcp \
  --port 80 \
  --cidr 0.0.0.0/0

aws ec2 authorize-security-group-ingress \
  --group-id $ALB_SG_ID \
  --protocol tcp \
  --port 443 \
  --cidr 0.0.0.0/0

# Security Group para ECS Tasks
aws ec2 create-security-group \
  --group-name movies-ecs-sg \
  --description "Security group for Movies ECS tasks"

ECS_SG_ID=$(aws ec2 describe-security-groups \
  --group-names movies-ecs-sg \
  --query 'SecurityGroups[0].GroupId' --output text)

# Permitir tráfego do ALB para ECS tasks
aws ec2 authorize-security-group-ingress \
  --group-id $ECS_SG_ID \
  --protocol tcp \
  --port 5000 \
  --source-group $ALB_SG_ID

aws ec2 authorize-security-group-ingress \
  --group-id $ECS_SG_ID \
  --protocol tcp \
  --port 80 \
  --source-group $ALB_SG_ID

# Security Group para RDS
aws ec2 create-security-group \
  --group-name movies-rds-sg \
  --description "Security group for Movies RDS"

RDS_SG_ID=$(aws ec2 describe-security-groups \
  --group-names movies-rds-sg \
  --query 'SecurityGroups[0].GroupId' --output text)

# Permitir conexão PostgreSQL do ECS
aws ec2 authorize-security-group-ingress \
  --group-id $RDS_SG_ID \
  --protocol tcp \
  --port 5432 \
  --source-group $ECS_SG_ID
```

### 3. Criar Banco de Dados RDS
```bash
# Criar subnet group para RDS
aws rds create-db-subnet-group \
  --db-subnet-group-name movies-db-subnet-group \
  --db-subnet-group-description "Subnet group for Movies database" \
  --subnet-ids subnet-xxxxxxxxx subnet-yyyyyyyyy

# Criar instância RDS
aws rds create-db-instance \
  --db-instance-identifier movies-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --engine-version 15.4 \
  --master-username movieuser \
  --master-user-password "MoviePass123!" \
  --allocated-storage 20 \
  --storage-type gp2 \
  --vpc-security-group-ids $RDS_SG_ID \
  --db-subnet-group-name movies-db-subnet-group \
  --backup-retention-period 7 \
  --storage-encrypted \
  --publicly-accessible false \
  --multi-az false

# Aguardar RDS ficar disponível
aws rds wait db-instance-available --db-instance-identifier movies-db
```

### 4. Configurar Secrets Manager
```bash
# Obter endpoint do RDS
RDS_ENDPOINT=$(aws rds describe-db-instances \
  --db-instance-identifier movies-db \
  --query 'DBInstances[0].Endpoint.Address' --output text)

# Criar secret para conexão do banco
aws secretsmanager create-secret \
  --name movies-db-connection-string \
  --description "Connection string for Movies database" \
  --secret-string "postgresql://movieuser:MoviePass123!@$RDS_ENDPOINT:5432/postgres"

# Criar secret key do Flask
aws secretsmanager create-secret \
  --name movies-flask-secret-key \
  --description "Secret key for Flask application" \
  --secret-string "$(openssl rand -base64 32)"
```

### 5. Criar Repositórios ECR
```bash
# Repositório para backend
aws ecr create-repository \
  --repository-name movies-backend \
  --region us-east-1

# Repositório para frontend
aws ecr create-repository \
  --repository-name movies-frontend \
  --region us-east-1

# Obter URLs dos repositórios
BACKEND_REPO=$(aws ecr describe-repositories \
  --repository-names movies-backend \
  --query 'repositories[0].repositoryUri' --output text)

FRONTEND_REPO=$(aws ecr describe-repositories \
  --repository-names movies-frontend \
  --query 'repositories[0].repositoryUri' --output text)

echo "Backend Repository: $BACKEND_REPO"
echo "Frontend Repository: $FRONTEND_REPO"
```

### 6. Criar Cluster ECS
```bash
aws ecs create-cluster \
  --cluster-name movies-cluster \
  --capacity-providers FARGATE \
  --default-capacity-provider-strategy capacityProvider=FARGATE,weight=1
```

### 7. Criar Application Load Balancer
```bash
# Obter subnets da VPC padrão
SUBNETS=$(aws ec2 describe-subnets \
  --filters "Name=default-for-az,Values=true" \
  --query 'Subnets[*].SubnetId' --output text | tr '\t' ' ')

# Criar ALB
aws elbv2 create-load-balancer \
  --name movies-alb \
  --subnets $SUBNETS \
  --security-groups $ALB_SG_ID \
  --scheme internet-facing \
  --type application \
  --ip-address-type ipv4

# Obter ARN do load balancer
ALB_ARN=$(aws elbv2 describe-load-balancers \
  --names movies-alb \
  --query 'LoadBalancers[0].LoadBalancerArn' --output text)

# Obter VPC ID
VPC_ID=$(aws ec2 describe-vpcs \
  --filters "Name=isDefault,Values=true" \
  --query 'Vpcs[0].VpcId' --output text)

# Criar target group para backend
aws elbv2 create-target-group \
  --name movies-backend-tg \
  --protocol HTTP \
  --port 5000 \
  --vpc-id $VPC_ID \
  --health-check-protocol HTTP \
  --health-check-path /health \
  --health-check-interval-seconds 30 \
  --health-check-timeout-seconds 5 \
  --healthy-threshold-count 2 \
  --unhealthy-threshold-count 2 \
  --target-type ip

# Criar target group para frontend
aws elbv2 create-target-group \
  --name movies-frontend-tg \
  --protocol HTTP \
  --port 80 \
  --vpc-id $VPC_ID \
  --health-check-protocol HTTP \
  --health-check-path / \
  --health-check-interval-seconds 30 \
  --health-check-timeout-seconds 5 \
  --healthy-threshold-count 2 \
  --unhealthy-threshold-count 2 \
  --target-type ip

# Obter ARNs dos target groups
BACKEND_TG_ARN=$(aws elbv2 describe-target-groups \
  --names movies-backend-tg \
  --query 'TargetGroups[0].TargetGroupArn' --output text)

FRONTEND_TG_ARN=$(aws elbv2 describe-target-groups \
  --names movies-frontend-tg \
  --query 'TargetGroups[0].TargetGroupArn' --output text)

# Criar listener para frontend (porta 80)
aws elbv2 create-listener \
  --load-balancer-arn $ALB_ARN \
  --protocol HTTP \
  --port 80 \
  --default-actions Type=forward,TargetGroupArn=$FRONTEND_TG_ARN

# Obter ARN do listener
LISTENER_ARN=$(aws elbv2 describe-listeners \
  --load-balancer-arn $ALB_ARN \
  --query 'Listeners[0].ListenerArn' --output text)

# Criar regra para direcionar /api/* para backend
aws elbv2 create-rule \
  --listener-arn $LISTENER_ARN \
  --priority 100 \
  --conditions Field=path-pattern,Values="/api/*" \
  --actions Type=forward,TargetGroupArn=$BACKEND_TG_ARN
```

### 8. Criar IAM Roles
```bash
# Role para execução de tasks
aws iam create-role \
  --role-name ecsTaskExecutionRole \
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [
      {
        "Effect": "Allow",
        "Principal": {
          "Service": "ecs-tasks.amazonaws.com"
        },
        "Action": "sts:AssumeRole"
      }
    ]
  }'

# Anexar policy necessária
aws iam attach-role-policy \
  --role-name ecsTaskExecutionRole \
  --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy

# Criar policy para acessar Secrets Manager
aws iam create-policy \
  --policy-name SecretsManagerReadPolicy \
  --policy-document '{
    "Version": "2012-10-17",
    "Statement": [
      {
        "Effect": "Allow",
        "Action": [
          "secretsmanager:GetSecretValue"
        ],
        "Resource": "*"
      }
    ]
  }'

# Anexar policy de Secrets Manager
SECRETS_POLICY_ARN=$(aws iam list-policies \
  --query 'Policies[?PolicyName==`SecretsManagerReadPolicy`].Arn' --output text)

aws iam attach-role-policy \
  --role-name ecsTaskExecutionRole \
  --policy-arn $SECRETS_POLICY_ARN

# Role para as tasks (opcional, se precisar de mais permissões)
aws iam create-role \
  --role-name ecsTaskRole \
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [
      {
        "Effect": "Allow",
        "Principal": {
          "Service": "ecs-tasks.amazonaws.com"
        },
        "Action": "sts:AssumeRole"
      }
    ]
  }'
```

### 9. Criar Log Groups
```bash
aws logs create-log-group --log-group-name /ecs/movies-backend
aws logs create-log-group --log-group-name /ecs/movies-frontend
```

## 🏗️ Build e Push das Imagens

### 1. Build das Imagens Localmente
```bash
# Login no ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin $BACKEND_REPO

# Build e push backend
cd backend
docker build -t $BACKEND_REPO:latest .
docker push $BACKEND_REPO:latest

# Build e push frontend
cd ../frontend
docker build -t $FRONTEND_REPO:latest .
docker push $FRONTEND_REPO:latest
```

### 2. Atualizar Task Definitions
Edite os arquivos em `infrastructure/` substituindo:
- `ACCOUNT_ID` pelo seu ID da conta AWS
- URLs dos repositórios ECR
- ARNs dos roles criados
- ARNs dos secrets

### 3. Registrar Task Definitions
```bash
cd ../infrastructure

# Substituir valores nos arquivos JSON
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# Editar backend-task-definition.json e frontend-task-definition.json
# com os valores corretos antes de executar:

aws ecs register-task-definition --cli-input-json file://backend-task-definition.json
aws ecs register-task-definition --cli-input-json file://frontend-task-definition.json
```

### 4. Criar Serviços ECS
```bash
# Obter subnets privadas (ou públicas se necessário)
SUBNET_1=$(echo $SUBNETS | cut -d' ' -f1)
SUBNET_2=$(echo $SUBNETS | cut -d' ' -f2)

# Criar serviço backend
aws ecs create-service \
  --cluster movies-cluster \
  --service-name movies-backend-service \
  --task-definition movies-backend-task \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[$SUBNET_1,$SUBNET_2],securityGroups=[$ECS_SG_ID],assignPublicIp=ENABLED}" \
  --load-balancers targetGroupArn=$BACKEND_TG_ARN,containerName=movies-backend,containerPort=5000

# Criar serviço frontend
aws ecs create-service \
  --cluster movies-cluster \
  --service-name movies-frontend-service \
  --task-definition movies-frontend-task \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[$SUBNET_1,$SUBNET_2],securityGroups=[$ECS_SG_ID],assignPublicIp=ENABLED}" \
  --load-balancers targetGroupArn=$FRONTEND_TG_ARN,containerName=movies-frontend,containerPort=80
```

## 🔧 Configuração do GitHub Actions

### 1. Secrets no GitHub
Adicione os seguintes secrets no repositório GitHub:
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`

### 2. Verificar Pipeline
O arquivo `.github/workflows/ci-cd.yml` já está configurado. Faça um commit na branch `main` para disparar o pipeline.

## ✅ Verificação do Deploy

### 1. Verificar Serviços
```bash
# Verificar status dos serviços
aws ecs describe-services \
  --cluster movies-cluster \
  --services movies-backend-service movies-frontend-service

# Verificar tasks rodando
aws ecs list-tasks --cluster movies-cluster
```

### 2. Verificar Load Balancer
```bash
# Obter DNS do load balancer
aws elbv2 describe-load-balancers \
  --names movies-alb \
  --query 'LoadBalancers[0].DNSName' --output text
```

### 3. Testar Aplicação
```bash
ALB_DNS=$(aws elbv2 describe-load-balancers \
  --names movies-alb \
  --query 'LoadBalancers[0].DNSName' --output text)

# Testar frontend
curl http://$ALB_DNS

# Testar backend
curl http://$ALB_DNS/api/health
```

## 🛠️ Manutenção

### Logs
```bash
# Ver logs do backend
aws logs tail /ecs/movies-backend --follow

# Ver logs do frontend
aws logs tail /ecs/movies-frontend --follow
```

### Scaling
```bash
# Escalar backend para 2 instâncias
aws ecs update-service \
  --cluster movies-cluster \
  --service movies-backend-service \
  --desired-count 2
```

### Updates
Pushe código para a branch `main` - o GitHub Actions fará o deploy automaticamente.

## 💰 Limpeza (Para evitar custos)

```bash
# Deletar serviços
aws ecs update-service --cluster movies-cluster --service movies-backend-service --desired-count 0
aws ecs update-service --cluster movies-cluster --service movies-frontend-service --desired-count 0
aws ecs delete-service --cluster movies-cluster --service movies-backend-service
aws ecs delete-service --cluster movies-cluster --service movies-frontend-service

# Deletar cluster
aws ecs delete-cluster --cluster movies-cluster

# Deletar load balancer
aws elbv2 delete-load-balancer --load-balancer-arn $ALB_ARN

# Deletar target groups
aws elbv2 delete-target-group --target-group-arn $BACKEND_TG_ARN
aws elbv2 delete-target-group --target-group-arn $FRONTEND_TG_ARN

# Deletar RDS
aws rds delete-db-instance --db-instance-identifier movies-db --skip-final-snapshot

# Deletar repositórios ECR
aws ecr delete-repository --repository-name movies-backend --force
aws ecr delete-repository --repository-name movies-frontend --force

# Deletar secrets
aws secretsmanager delete-secret --secret-id movies-db-connection-string --force-delete-without-recovery
aws secretsmanager delete-secret --secret-id movies-flask-secret-key --force-delete-without-recovery
```

---

**⚠️ Importante**: Este guia assume conhecimento básico da AWS. Para produção, considere implementar HTTPS, WAF, monitoramento avançado e backup automatizado.
