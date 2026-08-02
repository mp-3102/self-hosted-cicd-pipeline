import os
import socket
from datetime import datetime, timezone

from flask import Flask, jsonify

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "dev-local")
APP_ENV = os.getenv("APP_ENV", "local")


@app.route("/", methods=["GET"])
def index():
    return jsonify(
        {
            "message": "Hello from the CI/CD demo service",
            "environment": APP_ENV,
            "version": APP_VERSION,
            "hostname": socket.gethostname(),
        }
    )


@app.route("/health", methods=["GET"])
def health():
    """Used by Kubernetes liveness/readiness probes."""
    return jsonify(
        {
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    ), 200


@app.route("/info", methods=["GET"])
def info():
    return jsonify(
        {
            "service": "cicd-registry-demo",
            "environment": APP_ENV,
            "version": APP_VERSION,
        }
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)
