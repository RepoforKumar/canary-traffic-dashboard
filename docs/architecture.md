# Architecture

## Request and measurement flow

1. The dashboard runs as one Flask pod in the Kubernetes cluster.
2. A background worker sends an HTTP GET to the PetClinic Kubernetes Service at the configured interval.
3. The request passes through the dashboard pod's Istio sidecar (when namespace sidecar injection is enabled).
4. Istio's VirtualService applies weighted routing to the stable and canary subsets.
5. The dashboard inspects each successful response body for the configured canary marker.
6. It increments the matching in-memory counter; request errors increment the failure counter.
7. The browser polls `/stats` every two seconds and renders counts and percentages.

## Components

| Component | Responsibility |
|---|---|
| Flask | Dashboard UI and JSON statistics endpoint |
| Requests | Generates HTTP traffic to PetClinic |
| Kubernetes Deployment | Runs the dashboard container |
| ClusterIP Service | Internal access to the dashboard |
| Optional LoadBalancer Service | Temporary public browser access |
| Istio sidecars and routing rules | Apply the stable/canary traffic weights |

## Important measurement boundary

The displayed percentages represent the dashboard's own generated sample requests. They are not a count of all user traffic reaching PetClinic. Counters are held in process memory and reset when the pod restarts. Multiple dashboard replicas would each generate their own traffic and maintain independent counters.

The canary classifier depends on the response marker being present in the canary response. If the application changes its marker, update `CANARY_MARKER` accordingly.
