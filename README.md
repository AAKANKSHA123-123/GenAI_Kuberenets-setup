# GenAI Kubernetes Deployment

Complete end-to-end deployment pipeline for GenAI application on Google Cloud Platform.

## Architecture

- **Frontend**: genai-web (Next.js/React)
- **Backend**: genai-api (Python/FastAPI)
- **Model Broker**: model-broker (Python/FastAPI with Sentence Transformers)
- **Vector DB**: Qdrant
- **Metadata DB**: MongoDB
- **Orchestration**: Kubernetes (GKE)
- **CI/CD**: GitHub Actions
- **GitOps**: ArgoCD

## Prerequisites

1. GCP Project with billing enabled
2. GKE cluster created
3. GitHub repository
4. kubectl and gcloud CLI installed

## Setup Instructions

### 1. GCP Setup

```bash
chmod +x scripts/setup-gcp.sh
./scripts/setup-gcp.sh YOUR_PROJECT_ID
```

### 2. GitHub Secrets

Add these secrets to your GitHub repository:

- `GCP_PROJECT_ID`: Your GCP project ID
- `GCP_SA_KEY`: Contents of `github-actions-key.json`

### 3. Update Configuration

Replace `PROJECT_ID` in all manifests with your actual GCP project ID:

```bash
# On Linux/Mac
find . -type f -name "*.yaml" -exec sed -i 's/PROJECT_ID/your-project-id/g' {} +

# On Windows PowerShell
Get-ChildItem -Recurse -Filter *.yaml | ForEach-Object {
    (Get-Content $_.FullName) -replace 'PROJECT_ID', 'your-project-id' | Set-Content $_.FullName
}
```

Also update the GitHub repository URL in ArgoCD configs:
- `ops/argocd/app-dev.yaml`
- `ops/argocd/app-qa.yaml`

### 4. Create Secrets

```bash
chmod +x scripts/create-secrets.sh
./scripts/create-secrets.sh
```

### 5. Deploy

#### Manual Deployment

```bash
# Dev environment
kubectl apply -k env/dev/

# QA environment
kubectl apply -k env/qa/
```

#### ArgoCD Deployment

```bash
# Install ArgoCD
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Apply ArgoCD applications
kubectl apply -f ops/argocd/app-dev.yaml
kubectl apply -f ops/argocd/app-qa.yaml
```

## CI/CD Pipeline

The GitHub Actions workflow automatically:
1. Builds Docker images for all services
2. Pushes to Google Container Registry
3. Deploys to dev (on develop branch)
4. Deploys to QA (on main branch)

## Access

- Dev: https://dev.genai.example.com
- QA: https://qa.genai.example.com

**Note**: Update the domain names in `env/dev/ingress.yaml` and `env/qa/ingress.yaml` with your actual domains.

## Application Endpoints

### GenAI API
- Health: `GET /health`
- Ready: `GET /ready`
- Create Document: `POST /documents?content=<text>&metadata=<json>`
- Query Documents: `POST /query` (body: `{"query": "text", "top_k": 5}`)
- Get Document: `GET /documents/{id}`

### Model Broker
- Health: `GET /health`
- Ready: `GET /ready`
- Embed Text: `POST /embed` (body: `{"text": "text to embed"}`)

## Monitoring

```bash
# Check pod status
kubectl get pods -n genai-dev
kubectl get pods -n genai-qa

# View logs
kubectl logs -f deployment/genai-api -n genai-dev
kubectl logs -f deployment/model-broker -n genai-dev
kubectl logs -f deployment/genai-web -n genai-dev

# Check services
kubectl get svc -n genai-dev
kubectl get ingress -n genai-dev
```

## Troubleshooting

1. Check cluster connectivity: `kubectl cluster-info`
2. Verify secrets: `kubectl get secrets -n genai-dev`
3. Check ingress: `kubectl get ingress -n genai-dev`
4. Check persistent volumes: `kubectl get pvc -n genai-dev`
5. Describe pod for errors: `kubectl describe pod <pod-name> -n genai-dev`

## Project Structure

```
.
├── .github/workflows/     # CI/CD pipeline
├── apps/                  # Application source code
│   ├── genai-api/        # FastAPI backend
│   ├── genai-web/        # Next.js frontend
│   └── model-broker/     # Model serving service
├── manifests/            # Kubernetes manifests
│   ├── mongodb/          # MongoDB StatefulSet
│   ├── qdrant/          # Qdrant Deployment
│   ├── genai-api/       # API Deployment
│   ├── model-broker/    # Model Broker Deployment
│   └── genai-web/       # Web Deployment
├── env/                  # Environment configurations
│   ├── dev/             # Development environment
│   └── qa/              # QA environment
├── ops/                  # Operations configurations
│   ├── argocd/          # ArgoCD applications
│   └── rbac/            # RBAC roles and bindings
└── scripts/              # Setup and utility scripts
```

## License

MIT

