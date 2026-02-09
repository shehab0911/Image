# Deployment Guide

## Table of Contents

1. [AWS Deployment](#aws-deployment)
2. [Google Cloud Deployment](#google-cloud-deployment)
3. [Azure Deployment](#azure-deployment)
4. [Kubernetes](#kubernetes)
5. [On-Premises](#on-premises)

## AWS Deployment

### Architecture: ECS + RDS + ElastiCache

**1. Prepare Infrastructure**

```bash
# Create S3 bucket for outputs
aws s3 mb s3://multimodal-ai-outputs-prod

# Create RDS PostgreSQL
aws rds create-db-instance \
  --db-instance-identifier multimodal-ai-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username admin \
  --master-user-password YourPassword123

# Create ElastiCache Redis
aws elasticache create-cache-cluster \
  --cache-cluster-id multimodal-ai-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1
```

**2. Create ECR Repository**

```bash
# Create repository
aws ecr create-repository --repository-name multimodal-ai

# Build and push image
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker build -t multimodal-ai:latest .
docker tag multimodal-ai:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/multimodal-ai:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/multimodal-ai:latest
```

**3. Create ECS Cluster and Services**

```bash
# Create cluster
aws ecs create-cluster --cluster-name multimodal-ai

# Register task definition (create multimodal-ai-task-definition.json first)
aws ecs register-task-definition --cli-input-json file://multimodal-ai-task-definition.json

# Create API service
aws ecs create-service \
  --cluster multimodal-ai \
  --service-name api \
  --task-definition multimodal-ai:1 \
  --launch-type FARGATE \
  --desired-count 2

# Create worker services
aws ecs create-service \
  --cluster multimodal-ai \
  --service-name text-to-image-worker \
  --task-definition multimodal-ai-worker:1 \
  --launch-type FARGATE \
  --desired-count 2
```

**4. Auto-scaling**

```bash
# Register scalable target for API service
aws application-autoscaling register-scalable-target \
  --service-namespace ecs \
  --resource-id service/multimodal-ai/api \
  --scalable-dimension ecs:service:DesiredCount \
  --min-capacity 2 \
  --max-capacity 10

# Create scaling policy
aws application-autoscaling put-scaling-policy \
  --policy-name api-scaling \
  --service-namespace ecs \
  --resource-id service/multimodal-ai/api \
  --scalable-dimension ecs:service:DesiredCount \
  --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration TargetValue=70,PredefinedMetricSpecification={PredefinedMetricType=ECSServiceAverageCPUUtilization}
```

### Cost Optimization

- Use spot instances for workers
- Implement auto-scaling based on queue depth
- Use VPC endpoints to avoid NAT gateway costs
- Archive old task records to S3

## Google Cloud Deployment

### Architecture: Cloud Run + Cloud SQL + Firestore

**1. Setup GCP Project**

```bash
# Set project
gcloud config set project PROJECT_ID

# Enable APIs
gcloud services enable cloudrun.googleapis.com
gcloud services enable sqladmin.googleapis.com
gcloud services enable memcache.googleapis.com
gcloud services enable container.googleapis.com
```

**2. Create Cloud SQL**

```bash
gcloud sql instances create multimodal-ai-db \
  --database-version POSTGRES_14 \
  --tier db-f1-micro \
  --region us-central1

gcloud sql databases create multimodal_ai \
  --instance multimodal-ai-db
```

**3. Create Firestore Cache**

```bash
gcloud compute networks create multimodal-ai-network
gcloud compute networks peering connect multimodal-ai-network \
  --auto-create-routes
```

**4. Deploy API to Cloud Run**

```bash
gcloud run deploy multimodal-ai-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --set-env-vars DATABASE_URL=postgresql://user:pass@...,REDIS_URL=... \
  --memory 2Gi \
  --cpu 2 \
  --timeout 3600 \
  --max-instances 100
```

**5. Deploy Workers on Compute Engine**

```bash
# Create instance template
gcloud compute instance-templates create multimodal-ai-worker \
  --machine-type n1-standard-2 \
  --boot-disk-image projects/debian-cloud/global/images/debian-11 \
  --metadata-from-file cloud-init=worker-init.yaml

# Create instance group
gcloud compute instance-groups managed create multimodal-ai-workers \
  --base-instance-name multimodal-ai-worker \
  --template multimodal-ai-worker \
  --size 3 \
  --region us-central1
```

## Azure Deployment

### Architecture: Container Instances + Azure SQL + Redis

**1. Create Resource Group**

```bash
az group create --name multimodal-ai-rg --location eastus
```

**2. Create Azure Container Registry**

```bash
az acr create --resource-group multimodal-ai-rg \
  --name multimodalairegistry --sku Basic

az acr build --registry multimodalairegistry \
  --image multimodal-ai:latest .
```

**3. Create Azure SQL Database**

```bash
az sql server create \
  --name multimodal-ai-server \
  --resource-group multimodal-ai-rg \
  --location eastus \
  --admin-user azureuser \
  --admin-password Password123!

az sql db create \
  --resource-group multimodal-ai-rg \
  --server multimodal-ai-server \
  --name multimodal_ai
```

**4. Create Azure Cache for Redis**

```bash
az redis create \
  --resource-group multimodal-ai-rg \
  --name multimodal-ai-redis \
  --location eastus \
  --sku Basic \
  --vm-size c0
```

**5. Deploy to App Service**

```bash
# Create App Service plan
az appservice plan create \
  --name multimodal-ai-plan \
  --resource-group multimodal-ai-rg \
  --sku P1V2

# Create web app
az webapp create \
  --resource-group multimodal-ai-rg \
  --plan multimodal-ai-plan \
  --name multimodal-ai-api \
  --deployment-container-image-name multimodalairegistry.azurecr.io/multimodal-ai:latest
```

## Kubernetes

### Prerequisites

```bash
# Create cluster (using minikube locally or managed service)
kubectl cluster-info

# Install Helm
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
```

### 1. Create Helm Chart

```yaml
# helm/multimodal-ai/values.yaml
replicaCount: 3

image:
  repository: your-registry/multimodal-ai
  tag: latest

postgresql:
  enabled: true
  auth:
    username: multimodal
    password: ChangeMe123

redis:
  enabled: true
  auth:
    password: ChangeMe123

ingress:
  enabled: true
  className: nginx
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
  hosts:
    - host: api.multimodal-ai.com
      paths:
        - path: /
```

### 2. Deploy

```bash
# Add repositories
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo update

# Install
helm install multimodal-ai ./helm/multimodal-ai \
  --namespace multimodal-ai \
  --create-namespace

# Check status
kubectl get all -n multimodal-ai

# View logs
kubectl logs -n multimodal-ai -f deployment/multimodal-ai-api
```

### 3. Configure Auto-scaling

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: multimodal-ai-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: multimodal-ai-api
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```

### 4. Monitoring & Logging

```bash
# Install Prometheus
helm install prometheus bitnami/prometheus-operator

# Install Grafana
helm install grafana bitnami/grafana

# Install ELK stack
helm install elasticsearch bitnami/elasticsearch
helm install kibana bitnami/kibana
```

## On-Premises Deployment

### Hardware Requirements

- **Minimum**:
  - CPU: 8 cores
  - RAM: 32GB
  - GPU: NVIDIA RTX 3080+ (optional but recommended)
  - Storage: 500GB

- **Recommended**:
  - CPU: 32+ cores
  - RAM: 128GB
  - GPU: 2x NVIDIA A100
  - Storage: 2TB SSD

### 1. Setup Linux Server (Ubuntu 20.04+)

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y \
  python3.10 \
  python3-pip \
  postgresql \
  redis-server \
  docker.io \
  nvidia-docker2

# Install CUDA (if GPU)
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2004/x86_64/cuda-keyring_1.0-1_all.deb
sudo dpkg -i cuda-keyring_1.0-1_all.deb
sudo apt-get update
sudo apt-get -y install cuda
```

### 2. Install Application

```bash
# Clone repository
git clone https://github.com/your-org/multimodal-ai.git
cd multimodal-ai

# Create virtual environment
python3.10 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Setup Services

```bash
# Postgres
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Redis
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Initialize database
python -c "from app.config.database import init_db; init_db()"
```

### 4. Create Systemd Services

```bash
# API service
sudo tee /etc/systemd/system/multimodal-ai-api.service << EOF
[Unit]
Description=Multimodal AI API
After=network.target

[Service]
Type=notify
User=multimodal
WorkingDirectory=/opt/multimodal-ai
ExecStart=/opt/multimodal-ai/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Worker service
sudo tee /etc/systemd/system/multimodal-ai-worker@.service << EOF
[Unit]
Description=Multimodal AI Worker %i
After=network.target

[Service]
Type=simple
User=multimodal
WorkingDirectory=/opt/multimodal-ai
ExecStart=/opt/multimodal-ai/venv/bin/celery -A app.tasks worker -l info -Q %i
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable multimodal-ai-api
sudo systemctl start multimodal-ai-api

# Start workers
for queue in text_to_image image_to_image text_to_video image_to_text; do
  sudo systemctl enable multimodal-ai-worker@$queue
  sudo systemctl start multimodal-ai-worker@$queue
done
```

### 5. Configure Nginx

```nginx
upstream api {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name api.multimodal-ai.local;

    client_max_body_size 100M;

    location / {
        proxy_pass http://api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
}
```

## Monitoring & Maintenance

### Health Checks

```bash
# API health
curl http://localhost:8000/api/v1/health

# Database
pg_isready -h localhost

# Redis
redis-cli ping
```

### Backup Strategy

```bash
# Database backup
pg_dump multimodal_ai > backup_$(date +%Y%m%d).sql

# Upload to S3
aws s3 cp backup_*.sql s3://multimodal-ai-backups/

# Setup automated backup
0 2 * * * /path/to/backup-script.sh
```

### Performance Tuning

**PostgreSQL:**

```sql
-- Increase shared buffers
ALTER SYSTEM SET shared_buffers = '256MB';

-- Increase work_mem
ALTER SYSTEM SET work_mem = '64MB';

-- Increase maintenance_work_mem
ALTER SYSTEM SET maintenance_work_mem = '256MB';
```

**Redis:**

```
# In redis.conf
maxmemory 4gb
maxmemory-policy allkeys-lru
```

## Troubleshooting

### High CPU Usage

- Scale up worker instances
- Reduce num_inference_steps
- Enable GPU support
- Profile code with cProfile

### High Memory Usage

- Reduce batch size
- Enable model quantization
- Clear old task records
- Implement memory limits in workers

### Database Connection Errors

- Check connection pooling settings
- Verify network connectivity
- Monitor active connections
- Implement connection timeout

### Queue Backlog

- Add more workers
- Implement priority queues
- Implement task rate limiting
- Archive old records

## Security Hardening

1. **Network Security**
   - Use VPN/Bastion hosts
   - Enable firewall rules
   - Disable default ports
   - Use security groups

2. **Authentication**
   - Implement API key system
   - Use OAuth 2.0
   - Enable rate limiting
   - Add request signing

3. **Data Protection**
   - Enable encryption at rest
   - Use HTTPS/TLS
   - Encrypt database connections
   - Implement secret management

4. **Monitoring**
   - Enable audit logging
   - Set up alerts
   - Monitor suspicious activity
   - Regular security scanning
