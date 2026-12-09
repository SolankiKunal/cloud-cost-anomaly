# AWS Production Deployment Architecture

## Overview
This document outlines the production deployment blueprint for the **Cloud Cost Anomaly Prediction Platform** on Amazon Web Services (AWS). All infrastructure components are selected for high availability, security, cost efficiency (FinOps-friendly), and seamless scaling.

---

## Architecture Diagram (Mermaid)

```mermaid
flowchart TD
    subgraph Client["End Users / FinOps Practitioners"]
        Browser["Web Browser"]
    end

    subgraph Edge["Edge Layer (Global)"]
        CF["Amazon CloudFront CDN (HTTPS)"]
        S3["Amazon S3 Bucket (Static SPA React Assets)"]
    end

    subgraph VPC["Amazon VPC (Multi-AZ 10.0.0.0/16)"]
        subgraph PublicSubnets["Public Subnets (AZ-a / AZ-b)"]
            ALB["Application Load Balancer (ALB)"]
            NAT["NAT Gateway"]
        end

        subgraph PrivateAppSubnets["Private App Subnets"]
            ECS["Amazon ECS Fargate (FastAPI API Tasks)"]
            ECR["Amazon ECR (Docker Images)"]
        end

        subgraph PrivateDataSubnets["Private DB Subnets"]
            RDS[("Amazon RDS PostgreSQL 16 Multi-AZ")]
        end
    end

    subgraph Monitoring["Observability & Security"]
        CW["Amazon CloudWatch Logs & Metrics"]
        SM["AWS Secrets Manager (DB Credentials)"]
    end

    Browser -->|HTTPS / Port 443| CF
    CF -->|Static Assets| S3
    Browser -->|API Requests /api/*| ALB
    ALB -->|Forward :8000| ECS
    ECS -->|Image Pull| ECR
    ECS -->|Read / Write SQL| RDS
    ECS -->|Fetch DB Secret| SM
    ECS -->|Container Logs| CW
```

---

## AWS Service Selection Rationale

1. **Frontend Hosting: Amazon S3 + Amazon CloudFront**
   - **Service**: S3 Bucket configured with Origin Access Control (OAC) behind CloudFront CDN.
   - **Benefit**: Zero server maintenance, sub-second global asset delivery via edge caches, automatic TLS/SSL termination, and near-zero cost for static asset hosting.

2. **Backend Application: Amazon ECS on AWS Fargate**
   - **Service**: Elastic Container Service with serverless Fargate execution.
   - **Benefit**: No EC2 instance patching or OS overhead. Auto-scales from 1 to N tasks based on CPU/Memory or incoming request queue. Integrates natively with ECR and Application Load Balancer.

3. **Database: Amazon RDS PostgreSQL 16 (Multi-AZ)**
   - **Service**: Managed PostgreSQL instance in private DB subnets across two Availability Zones.
   - **Benefit**: Automated daily snapshots, point-in-time recovery, automated minor version upgrades, and storage auto-scaling.

4. **Container Registry: Amazon ECR**
   - **Service**: Elastic Container Registry with image vulnerability scanning on push.

5. **Secrets & Security: AWS Secrets Manager & AWS IAM**
   - **Service**: Store `DATABASE_URL` and API secrets encrypted via AWS KMS. Fargate task role retrieves credentials on container startup.

---

## Step-by-Step Deployment Guide

### Phase 1: Container Build & Push to Amazon ECR
```bash
# 1. Authenticate Docker with AWS ECR
aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.ap-south-1.amazonaws.com

# 2. Create ECR repositories
aws ecr create-repository --repository-name cloud-cost-backend --region ap-south-1
aws ecr create-repository --repository-name cloud-cost-frontend --region ap-south-1

# 3. Build & tag Docker images
docker build -t cloud-cost-backend -f backend/Dockerfile .
docker tag cloud-cost-backend:latest <ACCOUNT_ID>.dkr.ecr.ap-south-1.amazonaws.com/cloud-cost-backend:latest
docker push <ACCOUNT_ID>.dkr.ecr.ap-south-1.amazonaws.com/cloud-cost-backend:latest
```

### Phase 2: Amazon RDS PostgreSQL Setup
1. Launch an Amazon RDS instance:
   - Engine: PostgreSQL 16
   - Template: Free Tier (db.t4g.micro) or Production (db.r6g.large Multi-AZ)
   - DB Identifier: `cloud-cost-anomaly-db`
   - Master Username: `cloudcost_admin`
   - Security Group: Allow port 5432 ingress only from the ECS task security group.
2. Initialize schema:
   ```bash
   psql -h <RDS_ENDPOINT> -U cloudcost_admin -d cloud_cost_anomaly -f database/schema.sql
   ```

### Phase 3: ECS Fargate Backend Deployment
1. Create ECS Cluster:
   ```bash
   aws ecs create-cluster --cluster-name cloud-cost-cluster --region ap-south-1
   ```
2. Register Task Definition using `infrastructure/aws/ecs_task_definition.json`.
3. Create Fargate Service attached to Application Load Balancer target group.

### Phase 4: S3 + CloudFront Frontend Deployment
```bash
# 1. Build React production bundle
cd frontend
npm run build

# 2. Sync to S3 Bucket
aws s3 sync dist/ s3://<MY_BUCKET_NAME> --delete

# 3. Invalidate CloudFront Cache
aws cloudfront create-invalidation --distribution-id <DISTRIBUTION_ID> --paths "/*"
```

---

## Estimated AWS Cost Breakdown (Monthly)

| Service | Configuration | Monthly Cost (Est.) |
| :--- | :--- | :--- |
| **S3 + CloudFront** | 5GB Storage, 50GB Transfer | $0.50 (Free Tier eligible) |
| **ECS Fargate** | 1 Task (0.5 vCPU, 1 GB RAM) | ~$14.50 |
| **Application Load Balancer** | 1 ALB with 10 LCU | ~$18.00 |
| **Amazon RDS PostgreSQL** | db.t4g.micro (Single-AZ) | Free Tier / ~$13.00 |
| **AWS Secrets Manager** | 1 Secret | $0.40 |
| **Total Estimated Run Cost** | **Lean Cloud Prototype** | **~$35 - $45 / month** |
