# Deployment guide

## Prerequisites

- An EKS cluster with kubectl configured.
- Istio installed and sidecar injection enabled for the dashboard namespace.
- PetClinic reachable through `spring-petclinic.default.svc.cluster.local`.
- The PetClinic canary response contains `CANARY VERSION: V2`.
- Docker and access to the target container registry.

## Build and push to Amazon ECR

The deployment manifest currently references:

`271111372906.dkr.ecr.us-west-2.amazonaws.com/canary-traffic-dashboard:v1`

Authenticate Docker to ECR (using an AWS CLI profile with ECR permissions):

```bash
aws ecr get-login-password --region us-west-2 --profile dev | docker login --username AWS --password-stdin 271111372906.dkr.ecr.us-west-2.amazonaws.com
docker build -t canary-traffic-dashboard:v1 .
docker tag canary-traffic-dashboard:v1 271111372906.dkr.ecr.us-west-2.amazonaws.com/canary-traffic-dashboard:v1
docker push 271111372906.dkr.ecr.us-west-2.amazonaws.com/canary-traffic-dashboard:v1
```

If using a different AWS account, region, repository, or tag, change the image reference in `kubernetes/deployment.yaml`.

## Deploy

```bash
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
kubectl rollout status deployment/canary-traffic-dashboard
kubectl get pods -l app=canary-traffic-dashboard
kubectl get svc canary-traffic-dashboard
```

## Access locally

```bash
kubectl port-forward svc/canary-traffic-dashboard 8080:80
```

Open `http://localhost:8080`. JSON counters are available at `http://localhost:8080/stats`.

## Temporary public demo

```bash
kubectl apply -f kubernetes/public-service.yaml
kubectl get svc canary-traffic-dashboard-public
```

Wait for the external hostname, then browse to it over HTTP. AWS may take a few minutes to provision DNS. This Service creates a billable load balancer; delete it after screenshots/demo using the cleanup guide.
