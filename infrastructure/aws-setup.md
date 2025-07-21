# Scripts de deploy e configuração da AWS

## 1. Configuração inicial da infraestrutura

### Criar repositórios ECR
```bash
aws ecr create-repository --repository-name movies-backend --region us-east-1
aws ecr create-repository --repository-name movies-frontend --region us-east-1
```

### Criar cluster ECS
```bash
aws ecs create-cluster --cluster-name movies-cluster --capacity-providers FARGATE --default-capacity-provider-strategy capacityProvider=FARGATE,weight=1
```

### Criar banco de dados RDS
```bash
aws rds create-db-instance \
  --db-instance-identifier movies-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --engine-version 15.4 \
  --master-username movieuser \
  --master-user-password "YourSecurePassword123!" \
  --allocated-storage 20 \
  --storage-type gp2 \
  --vpc-security-group-ids sg-xxxxxxxxx \
  --db-subnet-group-name default \
  --backup-retention-period 7 \
  --storage-encrypted \
  --publicly-accessible \
  --multi-az false
```

## 2. Configuração de secrets

### Armazenar string de conexão do banco
```bash
aws secretsmanager create-secret \
  --name movies-db-connection-string \
  --description "String de conexão do banco de dados PostgreSQL" \
  --secret-string "postgresql://movieuser:YourSecurePassword123!@movies-db.xxxxxxxxx.us-east-1.rds.amazonaws.com:5432/postgres"
```

### Armazenar secret key do Flask
```bash
aws secretsmanager create-secret \
  --name movies-flask-secret-key \
  --description "Secret key para aplicação Flask" \
  --secret-string "$(openssl rand -base64 32)"
```

## 3. Criar grupos de logs
```bash
aws logs create-log-group --log-group-name /ecs/movies-backend
aws logs create-log-group --log-group-name /ecs/movies-frontend
```

## 4. Registrar task definitions
```bash
aws ecs register-task-definition --cli-input-json file://backend-task-definition.json
aws ecs register-task-definition --cli-input-json file://frontend-task-definition.json
```

## 5. Criar serviços ECS
```bash
# Backend service
aws ecs create-service \
  --cluster movies-cluster \
  --service-name movies-backend-service \
  --task-definition movies-backend-task \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxxxxxxxx],securityGroups=[sg-xxxxxxxxx],assignPublicIp=ENABLED}" \
  --load-balancers targetGroupArn=arn:aws:elasticloadbalancing:us-east-1:ACCOUNT_ID:targetgroup/movies-backend-tg/xxxxxxxxx,containerName=movies-backend,containerPort=5000

# Frontend service
aws ecs create-service \
  --cluster movies-cluster \
  --service-name movies-frontend-service \
  --task-definition movies-frontend-task \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxxxxxxxx],securityGroups=[sg-xxxxxxxxx],assignPublicIp=ENABLED}" \
  --load-balancers targetGroupArn=arn:aws:elasticloadbalancing:us-east-1:ACCOUNT_ID:targetgroup/movies-frontend-tg/xxxxxxxxx,containerName=movies-frontend,containerPort=80
```

## 6. Configurar Application Load Balancer

### Criar ALB
```bash
aws elbv2 create-load-balancer \
  --name movies-alb \
  --subnets subnet-xxxxxxxxx subnet-yyyyyyyyy \
  --security-groups sg-xxxxxxxxx \
  --scheme internet-facing \
  --type application \
  --ip-address-type ipv4
```

### Criar target groups
```bash
# Backend target group
aws elbv2 create-target-group \
  --name movies-backend-tg \
  --protocol HTTP \
  --port 5000 \
  --vpc-id vpc-xxxxxxxxx \
  --health-check-protocol HTTP \
  --health-check-path /health \
  --target-type ip

# Frontend target group
aws elbv2 create-target-group \
  --name movies-frontend-tg \
  --protocol HTTP \
  --port 80 \
  --vpc-id vpc-xxxxxxxxx \
  --health-check-protocol HTTP \
  --health-check-path / \
  --target-type ip
```

### Criar listeners
```bash
# Listener para frontend (porta 80)
aws elbv2 create-listener \
  --load-balancer-arn arn:aws:elasticloadbalancing:us-east-1:ACCOUNT_ID:loadbalancer/app/movies-alb/xxxxxxxxx \
  --protocol HTTP \
  --port 80 \
  --default-actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:us-east-1:ACCOUNT_ID:targetgroup/movies-frontend-tg/xxxxxxxxx

# Listener para backend (porta 5000 ou criar regra no frontend listener)
aws elbv2 create-rule \
  --listener-arn arn:aws:elasticloadbalancing:us-east-1:ACCOUNT_ID:listener/app/movies-alb/xxxxxxxxx/xxxxxxxxx \
  --priority 100 \
  --conditions Field=path-pattern,Values=/api/* \
  --actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:us-east-1:ACCOUNT_ID:targetgroup/movies-backend-tg/xxxxxxxxx
```

## Notas importantes:

1. Substitua `ACCOUNT_ID` pelo seu ID da conta AWS
2. Substitua `xxxxxxxxx` pelos IDs reais dos recursos (subnets, security groups, etc.)
3. Configure adequadamente os security groups para permitir tráfego HTTP/HTTPS
4. Para produção, considere usar HTTPS com certificado SSL/TLS
5. Configure adequadamente as variáveis de ambiente e secrets
