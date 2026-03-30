# DeployHive - Mini PaaS

DeployHive is a self-hosted mini PaaS built with Python FastAPI. It automates the deployment of GitHub repositories to Kubernetes on AWS EKS.

## Workflow
1. **GitHub Webhook**: Receives push events.
2. **Docker Builder**: Clones repo, builds Docker image, and pushes to a registry (Docker Hub/ECR).
3. **K8s Deployer**: Creates/Updates Kubernetes Deployment and Service.
4. **S3 Storage**: Uploads build logs for traceability.
5. **Prometheus**: Exposes metrics for monitoring.

## Features
- GitHub Webhook listener with HMAC signature verification.
- Asynchronous build and deployment pipeline.
- S3 integration for log persistence.
- K8s Python client for managing deployments.
- Prometheus metrics endpoint (`/metrics`).
- REST API to monitor deployment status (`/deployments`).

## Setup

### Prerequisites
- Docker & Docker Compose
- AWS Account (S3, EKS)
- Docker Hub or AWS ECR account
- GitHub Webhook configured with a secret

### Environment Variables
Create a `.env` file with the following:
```env
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_REGION=us-east-1
S3_BUCKET_NAME=your-logs-bucket

GITHUB_WEBHOOK_SECRET=your_webhook_secret

DOCKER_REGISTRY=docker.io/yourusername
DOCKER_USERNAME=yourusername
DOCKER_PASSWORD=yourpassword

APP_DOMAIN=deployhive.local
```

### Running Locally
```bash
docker-compose up --build
```

### Testing with Curl
You can simulate a GitHub webhook event:
```bash
# Calculate signature (secret: 'test_secret')
# echo -n '{"after":"sha123","repository":{"clone_url":"https://github.com/user/repo.git"}}' | openssl dgst -sha256 -hmac "test_secret"

curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -H "X-GitHub-Event: push" \
  -H "X-Hub-Signature-256: sha256=your_hmac_hex" \
  -d '{"after":"sha123","repository":{"clone_url":"https://github.com/user/repo.git"}}'
```

## API Endpoints
- `GET /deployments`: List all deployments.
- `GET /deployments/{id}`: Get status, image URL, logs URL, and endpoint.
- `GET /metrics`: Prometheus metrics.
