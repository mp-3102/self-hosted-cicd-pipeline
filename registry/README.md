# Self-Hosted Docker Registry

This spins up a private Docker registry with a web UI, replacing
dependency on public registries (Docker Hub, ACR, ECR) for internal
image storage.

## Quick start

```bash
cd registry
docker-compose up -d
```

- Registry API: `http://localhost:5000/v2/_catalog`
- Web UI: `http://localhost:8080`

## Push an image to it

```bash
docker build -t localhost:5000/sample-app:latest ../app
docker push localhost:5000/sample-app:latest
```

## Verify

```bash
curl http://localhost:5000/v2/_catalog
curl http://localhost:5000/v2/sample-app/tags/list
```

## Notes

- Data persists in the `registry-data` named volume across restarts.
- For production use over the network (not just localhost), put this
  behind Nginx/Apache with TLS and basic auth or token auth --
  the default registry image serves plain HTTP only.
- `REGISTRY_STORAGE_DELETE_ENABLED=true` allows pruning old tags via
  the UI or API, which matters once you're running rollback strategies.
