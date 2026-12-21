# Istio Canary Traffic Dashboard

A lightweight Flask dashboard that continuously sends HTTP requests to a Kubernetes service and visualizes the responses served by stable and canary workloads.

This project was built alongside the [Spring PetClinic GitOps](https://github.com/RepoforKumar/spring-petclinic-gitops) deployment on Amazon EKS. Istio routes requests between stable **v1 (90%)** and canary **v2 (10%)** workloads. The dashboard classifies each response and displays live counts, percentages, and failures.

## Live demonstration evidence

During the portfolio demo, the dashboard recorded:

| Metric | Observed result |
|---|---:|
| Stable v1 | 825 responses (90.4%) |
| Canary v2 | 88 responses (9.6%) |
| Failed requests | 0 |
| Successful responses | 913 |

These are observed sample results, not a promise of an exact ratio. Weighted routing is probabilistic, so percentages vary with sample size and time.

## Screenshots

### Live dashboard

![Live dashboard showing stable and canary traffic distribution](canary-screenshots/dashboard.webp)

### Stats API

![Stats endpoint returning stable, canary, and failed request counts](canary-screenshots/stats.webp)

### Kubernetes Service

![Kubernetes Service output showing the LoadBalancer Service used during the demo](canary-screenshots/kubernetes-service.webp)

The Kubernetes screenshot records the temporary public LoadBalancer used for the demonstration. That Service was deleted after validation; the default deployment remains internal.

## Architecture

```mermaid
flowchart LR
    B[Browser] -->|HTTP| LB[Optional AWS LoadBalancer]
    LB --> S[Kubernetes Service]
    S --> D[Dashboard Pod]
    D -->|periodic HTTP requests| I[Istio sidecar]
    I -->|90%| V1[PetClinic stable v1]
    I -->|10%| V2[PetClinic canary v2]
    V1 --> D
    V2 --> D
    D -->|/stats JSON| B
```

The dashboard is a traffic generator and response observer. It measures the responses to its own synthetic requests; it does **not** measure all application traffic from real users.

## Features

- Live dashboard with automatic refresh.
- Counts for stable v1, canary v2, and failed requests.
- Percentages calculated from successful responses.
- Background request generator with configurable target and interval.
- Kubernetes readiness and liveness probes.
- ClusterIP deployment by default; public LoadBalancer is optional.

## Repository layout

```text
.
├── app.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── kubernetes/
│   ├── deployment.yaml
│   ├── service.yaml
│   └── public-service.yaml
└── docs/
    ├── architecture.md
    ├── deployment-guide.md
    ├── traffic-validation.md
    └── cleanup.md
```

## Configuration

| Environment variable | Default | Description |
|---|---|---|
| `PETCLINIC_URL` | `http://spring-petclinic.default.svc.cluster.local/` | Kubernetes service URL to observe |
| `POLL_INTERVAL_SECONDS` | `0.5` | Delay between generated requests |
| `REQUEST_TIMEOUT_SECONDS` | `5` | HTTP request timeout |
| `CANARY_MARKER` | `CANARY VERSION: V2` | Text used to identify a v2 response |

The PetClinic application must return the configured marker in its canary response. Responses without the marker are classified as v1.

## Build and deploy

Build and push the image to your container registry, then update the image reference in `kubernetes/deployment.yaml`.

```bash
docker build -t canary-traffic-dashboard:v1 .
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
kubectl rollout status deployment/canary-traffic-dashboard
kubectl get pods -l app=canary-traffic-dashboard
```

For a local test without a public endpoint:

```bash
kubectl port-forward svc/canary-traffic-dashboard 8080:80
```

Open `http://localhost:8080` and inspect `http://localhost:8080/stats`.

See [docs/deployment-guide.md](docs/deployment-guide.md) for the ECR/EKS workflow.

## Optional public access

The default Service is internal (`ClusterIP`). Only if a public demo is required, apply:

```bash
kubectl apply -f kubernetes/public-service.yaml
kubectl get svc canary-traffic-dashboard-public
```

This provisions a billable AWS load balancer. Use the assigned hostname and remove the public Service after the demo:

```bash
kubectl delete -f kubernetes/public-service.yaml
```

Keep the ClusterIP Service for internal access. See [docs/cleanup.md](docs/cleanup.md).

## Security and operational notes

- The public Service exposes the dashboard only; PetClinic remains a ClusterIP service.
- The dashboard has no authentication in this demo. Do not expose it publicly for long-term production use without authentication, TLS, and appropriate network controls.
- The app generates synthetic traffic continuously. Keep the replica count at one unless you intentionally want multiple generators.
- This is a demonstration/observability aid, not a replacement for Prometheus, Grafana, Istio telemetry, or production monitoring.
- Avoid committing registry credentials, kubeconfig files, AWS keys, or secrets.

## Related project

[Spring PetClinic GitOps – Kubernetes and Istio canary deployment](https://github.com/RepoforKumar/spring-petclinic-gitops)

## License

No license has been added yet. All rights reserved unless a license is added to this repository.
