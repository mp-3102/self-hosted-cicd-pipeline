# Self-Hosted CI/CD Pipeline with Private Docker Registry

A demonstration of a self-hosted, zero-external-dependency CI/CD pipeline:
code push → automated tests → Docker build → push to a **private,
self-hosted registry** → environment-specific deployment to Kubernetes
(dev / test / prod), with a scripted rollback path for fast recovery.

This mirrors a production pipeline I built and operate at work, scaled
down here into something anyone can clone and run locally.

![Architecture](docs/architecture.svg)

## Why self-hosted registry instead of Docker Hub / ACR / ECR

- No rate limits, no external network dependency for internal deploys
- Full control over retention, deletion, and access
- Meaningfully lower image pull latency for on-prem / bare-metal targets

## Stack

| Layer | Tool |
|---|---|
| CI/CD | Azure DevOps Pipelines |
| Container registry | Self-hosted `registry:2` + web UI |
| Orchestration | Kubernetes (dev / test / prod namespaces) |
| App | Python (Flask) |
| Rollback | Bash script targeting a known-good image tag |

## Repo layout

```
cicd-registry-pipeline/
├── app/                   # sample Flask microservice + tests + Dockerfile
├── registry/              # docker-compose for the self-hosted registry
├── k8s/
│   ├── namespaces.yaml
│   ├── dev/                # 1 replica
│   ├── test/                # 2 replicas
│   └── prod/                # 3 replicas, rolling update, pod anti-affinity
├── scripts/
│   └── rollback.sh        # redeploy a previous build id in minutes
├── azure-pipelines.yml    # the actual pipeline: test -> build -> push -> deploy
└── docs/
    └── architecture.svg
```

## Running it end to end locally

**Prerequisites:** Docker, `kubectl`, and a local cluster (`minikube` or `kind`).

**1. Start the self-hosted registry**
```bash
cd registry
docker-compose up -d
```
Registry: `http://localhost:5000/v2/_catalog` · UI: `http://localhost:8080`

**2. Build and push the app image manually (what the pipeline automates)**
```bash
cd ../app
docker build -t localhost:5000/sample-app:dev-latest .
docker push localhost:5000/sample-app:dev-latest
```

**3. Deploy to the dev namespace**
```bash
cd ..
kubectl apply -f k8s/namespaces.yaml
kubectl apply -f k8s/dev/
kubectl get pods -n dev
```

**4. Hit the app**
```bash
minikube service sample-app-service -n dev --url
curl <returned-url>/health
```

**5. Simulate a rollback**
```bash
./scripts/rollback.sh dev <previous-build-id>
```

## How the pipeline maps branches to environments

| Branch | Namespace | Replicas |
|---|---|---|
| `dev` | `dev` | 1 |
| `test` | `test` | 2 |
| `main` | `prod` | 3 (rolling update, zero max-unavailable) |

See [`azure-pipelines.yml`](azure-pipelines.yml) for the full stage
definitions — tests run first as a quality gate; the build only
proceeds if they pass.

## What this demonstrates

- Environment-specific K8s configuration (resource limits, replica counts,
  rollout strategy) rather than one manifest reused everywhere
- A pipeline that gates on tests before it ever builds or pushes an image
- Fast recovery: `rollback.sh` re-points a deployment at a previously
  pushed, known-good tag instead of triggering a full rebuild

## A note on scope

This is a demonstration pipeline, validated with a local self-hosted
registry and a local Kubernetes cluster. The `azure-pipelines.yml` file
reflects the real stage structure and conditions I use in production;
running it against a live Azure DevOps project would additionally need
a registered agent pool and a `kubectl` context pointed at a real cluster.

## Possible next steps

- [ ] Helm chart instead of raw manifests
- [ ] Secrets management (Azure Key Vault / Sealed Secrets)
- [ ] Automated rollback triggered by failed health checks, not manual
- [ ] Image vulnerability scanning stage (Trivy) before push

## Author

Meet Prajapati — DevOps Engineer
[LinkedIn](https://linkedin.com/in/meet-prajapati-066570245)
