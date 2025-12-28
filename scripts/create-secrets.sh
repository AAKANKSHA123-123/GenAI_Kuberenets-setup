#!/bin/bash

# Create MongoDB secrets
kubectl create secret generic mongodb-secret \
  --from-literal=username=admin \
  --from-literal=password=$(openssl rand -base64 32) \
  --namespace=genai-dev \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl create secret generic mongodb-secret \
  --from-literal=username=admin \
  --from-literal=password=$(openssl rand -base64 32) \
  --namespace=genai-qa \
  --dry-run=client -o yaml | kubectl apply -f -

echo "Secrets created successfully"

