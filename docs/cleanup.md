# Cleanup and cost control

The dashboard's default ClusterIP Service is internal and does not create a public AWS load balancer.

## Remove public access after a demo

```bash
kubectl delete -f kubernetes/public-service.yaml
```

Verify the public Service is gone and the internal Service remains:

```bash
kubectl get svc canary-traffic-dashboard
kubectl get svc canary-traffic-dashboard-public
```

The second command should report NotFound. AWS load balancer deletion is asynchronous; verify in the AWS console or CLI that the load balancer has been deprovisioned.

## Remove the dashboard entirely

Only if the dashboard is no longer needed:

```bash
kubectl delete -f kubernetes/public-service.yaml --ignore-not-found
kubectl delete -f kubernetes/service.yaml
kubectl delete -f kubernetes/deployment.yaml
```

Deleting the Kubernetes Deployment and Services does not delete the ECR repository or image. Remove registry artifacts separately only if you are certain they are no longer needed.
