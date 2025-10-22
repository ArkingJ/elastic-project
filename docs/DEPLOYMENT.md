# Deployment Guide

## Production Deployment

This guide covers deploying the Elastic-Powered Customer Support Intelligence system to production on Google Cloud Platform (GCP).

## Prerequisites

- GCP account with billing enabled
- `gcloud` CLI installed and configured
- `kubectl` installed
- Docker installed
- Terraform (optional, for infrastructure as code)

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Google Cloud Platform                     │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Cloud Load Balancing                     │  │
│  └──────────────────────────────────────────────────────┘  │
│                         │                                   │
│  ┌──────────────────────┼──────────────────────────────┐  │
│  │                      │                               │  │
│  │  ┌──────────────┐   ┌──────────────┐   ┌──────────┐ │  │
│  │  │ GKE Cluster  │   │  Cloud SQL   │   │ Firestore│ │  │
│  │  │              │   │  (Postgres)  │   │          │ │  │
│  │  │ ┌──────────┐ │   └──────────────┘   └──────────┘ │  │
│  │  │ │ Frontend │ │                                     │  │
│  │  │ ├──────────┤ │   ┌──────────────┐                 │  │
│  │  │ │ Backend  │ │   │ Elasticsearch│                 │  │
│  │  │ ├──────────┤ │   │ (Managed)    │                 │  │
│  │  │ │ Kibana   │ │   └──────────────┘                 │  │
│  │  │ └──────────┘ │                                     │  │
│  │  └──────────────┘   ┌──────────────┐                 │  │
│  │                     │  Cloud CDN   │                 │  │
│  │                     └──────────────┘                 │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Fivetran (Data Integration)                  │  │
│  │              ↓                                        │  │
│  │         BigQuery (Data Warehouse)                    │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Step 1: Prepare GCP Project

### 1.1 Create GCP Project

```bash
gcloud projects create elastic-support-intelligence
gcloud config set project elastic-support-intelligence
```

### 1.2 Enable Required APIs

```bash
gcloud services enable \
  container.googleapis.com \
  compute.googleapis.com \
  cloudsql.googleapis.com \
  cloudkms.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com
```

### 1.3 Set Up Service Accounts

```bash
# Create service account for GKE
gcloud iam service-accounts create gke-sa \
  --display-name="GKE Service Account"

# Create service account for BigQuery
gcloud iam service-accounts create bigquery-sa \
  --display-name="BigQuery Service Account"

# Grant permissions
gcloud projects add-iam-policy-binding elastic-support-intelligence \
  --member=serviceAccount:gke-sa@elastic-support-intelligence.iam.gserviceaccount.com \
  --role=roles/container.developer

gcloud projects add-iam-policy-binding elastic-support-intelligence \
  --member=serviceAccount:bigquery-sa@elastic-support-intelligence.iam.gserviceaccount.com \
  --role=roles/bigquery.admin
```

## Step 2: Set Up Infrastructure

### 2.1 Create GKE Cluster

```bash
gcloud container clusters create support-intelligence-cluster \
  --zone=us-central1-a \
  --num-nodes=3 \
  --machine-type=n1-standard-2 \
  --enable-autoscaling \
  --min-nodes=3 \
  --max-nodes=10 \
  --enable-autorepair \
  --enable-autoupgrade \
  --addons=HorizontalPodAutoscaling,HttpLoadBalancing \
  --workload-pool=elastic-support-intelligence.svc.id.goog
```

### 2.2 Get Cluster Credentials

```bash
gcloud container clusters get-credentials support-intelligence-cluster \
  --zone=us-central1-a
```

### 2.3 Create Cloud SQL Instance

```bash
gcloud sql instances create support-db \
  --database-version=POSTGRES_14 \
  --tier=db-f1-micro \
  --region=us-central1 \
  --backup-start-time=03:00 \
  --enable-bin-log
```

### 2.4 Create BigQuery Dataset

```bash
bq mk --dataset \
  --location=US \
  --description="Support Intelligence Data Warehouse" \
  support_intelligence
```

## Step 3: Set Up Elasticsearch

### 3.1 Deploy Elasticsearch (Option 1: Managed Service)

```bash
# Use Elastic Cloud or deploy on GKE
# For production, use Elastic Cloud: https://cloud.elastic.co
```

### 3.2 Deploy Elasticsearch on GKE (Option 2)

```bash
# Add Elastic Helm repository
helm repo add elastic https://helm.elastic.co
helm repo update

# Create namespace
kubectl create namespace elastic

# Deploy Elasticsearch
helm install elasticsearch elastic/elasticsearch \
  --namespace elastic \
  --values elasticsearch-values.yaml
```

**elasticsearch-values.yaml:**
```yaml
replicas: 3
minimumMasterNodes: 2

resources:
  requests:
    memory: "2Gi"
    cpu: "1000m"
  limits:
    memory: "2Gi"
    cpu: "1000m"

persistence:
  enabled: true
  size: 50Gi

env:
  ELASTIC_PASSWORD: ${ELASTIC_PASSWORD}
```

## Step 4: Build and Push Docker Images

### 4.1 Set Up Container Registry

```bash
gcloud auth configure-docker gcr.io

# Create repository
gcloud artifacts repositories create support-intelligence \
  --repository-format=docker \
  --location=us-central1
```

### 4.2 Build and Push Images

```bash
# Backend API
docker build -t gcr.io/elastic-support-intelligence/backend:latest \
  ./backend/api
docker push gcr.io/elastic-support-intelligence/backend:latest

# Frontend
docker build -t gcr.io/elastic-support-intelligence/frontend:latest \
  ./frontend
docker push gcr.io/elastic-support-intelligence/frontend:latest
```

## Step 5: Deploy to Kubernetes

### 5.1 Create Kubernetes Manifests

**backend-deployment.yaml:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  namespace: default
spec:
  replicas: 3
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: backend
        image: gcr.io/elastic-support-intelligence/backend:latest
        ports:
        - containerPort: 5000
        env:
        - name: ELASTICSEARCH_HOST
          value: elasticsearch
        - name: ELASTICSEARCH_PORT
          value: "9200"
        - name: BQ_PROJECT_ID
          value: elastic-support-intelligence
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: backend-service
  namespace: default
spec:
  selector:
    app: backend
  ports:
  - protocol: TCP
    port: 5000
    targetPort: 5000
  type: LoadBalancer
```

**frontend-deployment.yaml:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: frontend
  namespace: default
spec:
  replicas: 2
  selector:
    matchLabels:
      app: frontend
  template:
    metadata:
      labels:
        app: frontend
    spec:
      containers:
      - name: frontend
        image: gcr.io/elastic-support-intelligence/frontend:latest
        ports:
        - containerPort: 3000
        env:
        - name: REACT_APP_API_URL
          value: http://backend-service:5000
        resources:
          requests:
            memory: "256Mi"
            cpu: "100m"
          limits:
            memory: "512Mi"
            cpu: "250m"
---
apiVersion: v1
kind: Service
metadata:
  name: frontend-service
  namespace: default
spec:
  selector:
    app: frontend
  ports:
  - protocol: TCP
    port: 3000
    targetPort: 3000
  type: LoadBalancer
```

### 5.2 Deploy to Kubernetes

```bash
kubectl apply -f backend-deployment.yaml
kubectl apply -f frontend-deployment.yaml

# Check deployment status
kubectl get deployments
kubectl get services
```

## Step 6: Set Up CI/CD

### 6.1 Create Cloud Build Configuration

**cloudbuild.yaml:**
```yaml
steps:
  # Build backend
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/backend:$SHORT_SHA', './backend/api']
  
  # Push backend
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/backend:$SHORT_SHA']
  
  # Build frontend
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/frontend:$SHORT_SHA', './frontend']
  
  # Push frontend
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/frontend:$SHORT_SHA']
  
  # Deploy to GKE
  - name: 'gcr.io/cloud-builders/kubectl'
    args:
      - 'set'
      - 'image'
      - 'deployment/backend'
      - 'backend=gcr.io/$PROJECT_ID/backend:$SHORT_SHA'
      - '--record'
      - '-n=default'
    env:
      - 'CLOUDSDK_COMPUTE_ZONE=us-central1-a'
      - 'CLOUDSDK_CONTAINER_CLUSTER=support-intelligence-cluster'

images:
  - 'gcr.io/$PROJECT_ID/backend:$SHORT_SHA'
  - 'gcr.io/$PROJECT_ID/frontend:$SHORT_SHA'
```

### 6.2 Connect GitHub Repository

```bash
gcloud builds connect --repository-name=elastic-support-intelligence \
  --repository-owner=YOUR_GITHUB_USERNAME \
  --region=us-central1
```

## Step 7: Configure Monitoring

### 7.1 Set Up Cloud Monitoring

```bash
# Create uptime check
gcloud monitoring uptime-checks create \
  --display-name="Support Intelligence API" \
  --resource-type=uptime-url \
  --monitored-resource-labels=host=backend-service:5000
```

### 7.2 Create Alerts

```bash
# High error rate alert
gcloud alpha monitoring policies create \
  --notification-channels=CHANNEL_ID \
  --display-name="High Error Rate" \
  --condition-display-name="Error rate > 5%" \
  --condition-threshold-value=5
```

## Step 8: Configure Logging

### 8.1 Enable Cloud Logging

```bash
# Logs are automatically collected
# View logs
gcloud logging read "resource.type=k8s_container" --limit 50
```

## Step 9: Set Up Backups

### 9.1 Configure Cloud SQL Backups

```bash
gcloud sql backups create \
  --instance=support-db \
  --description="Manual backup"

# Enable automated backups
gcloud sql instances patch support-db \
  --backup-start-time=03:00 \
  --enable-bin-log
```

### 9.2 Configure Elasticsearch Snapshots

```bash
# Configure snapshot repository
curl -X PUT "localhost:9200/_snapshot/backup" \
  -H 'Content-Type: application/json' \
  -d'{
    "type": "gcs",
    "settings": {
      "bucket": "support-intelligence-backups",
      "base_path": "elasticsearch"
    }
  }'

# Create snapshot
curl -X PUT "localhost:9200/_snapshot/backup/snapshot-1"
```

## Step 10: Configure Domain and SSL

### 10.1 Reserve Static IP

```bash
gcloud compute addresses create support-intelligence-ip \
  --global
```

### 10.2 Configure DNS

```bash
# Get the static IP
gcloud compute addresses describe support-intelligence-ip --global

# Add DNS record pointing to the IP
# support.example.com -> [STATIC_IP]
```

### 10.3 Set Up SSL Certificate

```bash
# Create managed certificate
gcloud compute ssl-certificates create support-intelligence-cert \
  --domains=support.example.com
```

## Step 11: Performance Tuning

### 11.1 Configure Auto-Scaling

```bash
kubectl autoscale deployment backend \
  --min=3 \
  --max=10 \
  --cpu-percent=70

kubectl autoscale deployment frontend \
  --min=2 \
  --max=5 \
  --cpu-percent=80
```

### 11.2 Configure Resource Quotas

```bash
kubectl create quota default-quota \
  --hard=requests.cpu=10,requests.memory=20Gi,limits.cpu=20,limits.memory=40Gi
```

## Monitoring and Maintenance

### Health Checks

```bash
# Check cluster health
kubectl get nodes
kubectl get pods

# Check service status
kubectl get services

# View logs
kubectl logs -f deployment/backend
kubectl logs -f deployment/frontend
```

### Scaling

```bash
# Manual scaling
kubectl scale deployment backend --replicas=5

# Check horizontal pod autoscaler
kubectl get hpa
```

### Updates

```bash
# Update image
kubectl set image deployment/backend \
  backend=gcr.io/elastic-support-intelligence/backend:v2.0

# Rollback if needed
kubectl rollout undo deployment/backend
```

## Troubleshooting

### Pod Not Starting

```bash
kubectl describe pod <pod-name>
kubectl logs <pod-name>
```

### Service Not Accessible

```bash
kubectl get svc
kubectl port-forward svc/backend-service 5000:5000
```

### Database Connection Issues

```bash
# Check Cloud SQL proxy
kubectl get pods -l app=cloudsql-proxy

# Test connection
gcloud sql connect support-db --user=postgres
```

## Cost Optimization

1. Use committed use discounts for GKE
2. Enable cluster autoscaling
3. Use preemptible VMs for non-critical workloads
4. Implement resource quotas
5. Monitor and optimize queries

## Security Best Practices

1. Enable RBAC on GKE
2. Use network policies
3. Implement Pod Security Policies
4. Enable audit logging
5. Use secrets management
6. Implement rate limiting
7. Enable DDoS protection

## Disaster Recovery

### Backup Strategy

- Daily automated backups
- Cross-region replication
- Regular backup testing

### Recovery Procedures

1. Restore from backup
2. Verify data integrity
3. Run smoke tests
4. Restore to production

## Support

For deployment issues:
- Check GCP documentation
- Review Kubernetes logs
- Contact GCP support
- Review application logs
