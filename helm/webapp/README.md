# Helm chart `R89TY7HW` (directory `helm/webapp`)

Deploys the complete homework application into one namespace (`r89ty7`):

| Template | Resource |
|---|---|
| `python-deployment.yaml` | Deployment `python-backend` (APP_MODE=server) |
| `python-service.yaml` | ClusterIP Service `python-backend` |
| `python-hpa.yaml` | HPA `python-hpa` (autoscaling/v2, CPU) |
| `nginx-deployment.yaml` | Deployment `nginx-frontend` |
| `nginx-service.yaml` | NodePort Service `nginx-frontend` |
| `nginx-configmap.yaml` | ConfigMap `nginx-config` (default.conf + index.html from `files/index.html`) |
| `load-generator-deployment.yaml` | Deployment `python-load-generator` (same image, APP_MODE=load-generator) |
| `load-generator-configmap.yaml` | ConfigMap `load-generator-config` |

The namespace is **not** a template - it is created with `helm install --create-namespace`.

## Install / upgrade / uninstall

```bash
./deploy.sh                               # from the repository root: install or upgrade
helm upgrade --install webapp ./helm/webapp --namespace r89ty7 --create-namespace   # equivalent
helm uninstall webapp -n r89ty7
```

## Most important values (`values.yaml`)

| Value | Default |
|---|---|
| `python.image.repository` / `python.image.tag` | `bnorbi724/python-homework` / `1.0` |
| `python.replicas` | 2 |
| `python.resources.requests.cpu/memory` | 100m / 128Mi |
| `python.resources.limits.cpu/memory` | 500m / 256Mi |
| `python.service.port` | RandomPort-1 |
| `hpa.minReplicas` / `hpa.maxReplicas` / `hpa.targetCPUUtilizationPercentage` | 2 / 5 / 50 |
| `nginx.replicas` | 1 |
| `nginx.service.nodePort` | RandomPort-2 |
| `nginx.resources` | 50m/64Mi request, 250m/128Mi limit |
| `loadGenerator.replicas` | 1 |
| `loadGenerator.resources` | 50m/64Mi request, 200m/128Mi limit |
| `loadGenerator.config.requestInterval` / `computeDuration` / `concurrentRequests` | 1 / 5 / 3 |

Changing a load-generator or nginx config value and running `./deploy.sh` changes the
`checksum/...` Pod annotation, so Helm automatically rolls the affected Pods and the new
configuration is used immediately.

To use other settings, edit `values.yaml` and run `./deploy.sh` again.
