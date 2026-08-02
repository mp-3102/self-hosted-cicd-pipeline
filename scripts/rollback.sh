set -euo pipefail

NAMESPACE="${1:?Usage: rollback.sh <namespace> <build-id>}"
BUILD_ID="${2:?Usage: rollback.sh <namespace> <build-id>}"
REGISTRY_URL="localhost:5000"
IMAGE_NAME="sample-app"

echo "Rolling back deployment/sample-app in namespace '${NAMESPACE}' to build ${BUILD_ID}..."

kubectl set image "deployment/sample-app" \
  "sample-app=${REGISTRY_URL}/${IMAGE_NAME}:${BUILD_ID}" \
  -n "${NAMESPACE}"

kubectl rollout status "deployment/sample-app" -n "${NAMESPACE}"

echo "Rollback complete. ${NAMESPACE} is now running build ${BUILD_ID}."
