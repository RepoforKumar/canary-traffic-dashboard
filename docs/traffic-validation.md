# Traffic validation

## Validate Kubernetes resources

```bash
kubectl get deployment canary-traffic-dashboard
kubectl get pods -l app=canary-traffic-dashboard
kubectl get svc canary-traffic-dashboard
```

## Validate dashboard endpoints

With port-forward running:

```bash
curl -i http://localhost:8080/healthz
curl http://localhost:8080/stats
```

Expected JSON shape:

```json
{"failed":0,"v1":825,"v2":88}
```

The values above are an example of the recorded demo evidence, not fixed expected values. Counters increase while the traffic generator is running.

## Recorded demo result

A browser screenshot captured 913 successful responses:

- Stable v1: 825 (90.4%)
- Canary v2: 88 (9.6%)
- Failed: 0

The CLI counter snapshot taken later showed higher values because the background worker continued generating requests between captures. This is expected.

## Interpret the percentages

Istio's 90/10 weighted route does not guarantee that every small batch contains exactly 90% and 10%. The observed distribution varies statistically. Larger samples generally provide a more stable estimate.

A zero failure count means the dashboard's generated HTTP requests completed successfully during that observation window; it is not a full application availability SLO.
