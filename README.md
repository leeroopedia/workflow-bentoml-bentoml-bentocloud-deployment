# BentoCloud Deployment Workflow

> Deploy BentoML services to BentoCloud's managed inference platform with automated scaling, GPU allocation, and full lifecycle management.

## Overview

### What is this?

A complete, step-by-step workflow for deploying machine learning services built with [BentoML](https://github.com/bentoml/BentoML) to [BentoCloud](https://cloud.bentoml.com), the managed inference platform. It covers every stage from authentication through deployment creation, endpoint invocation, updates, and teardown.

### Why use this?

Deploying ML models to production typically involves managing Docker containers, Kubernetes clusters, GPU scheduling, autoscaling policies, and load balancers. BentoCloud handles all of that infrastructure, and this workflow provides a clean Python interface and CLI scripts for the entire deployment lifecycle — so you can go from a trained model to a production HTTPS endpoint without writing infrastructure code.

### When to use this?

Use this workflow when you have a working BentoML service and want to:

- Deploy it to managed cloud infrastructure with automatic scaling
- Avoid self-managing Kubernetes, Docker, or GPU scheduling
- Programmatically manage deployments (create, update, scale, terminate) from Python or CI/CD

**Example use cases:**

- Deploying an LLM inference service with GPU autoscaling
- Running a real-time image classification API that scales to zero when idle
- Managing staging and production deployments of ML services from a CI pipeline

---

## Quick Start

### Prerequisites

- Python 3.10+
- A [BentoCloud account](https://cloud.bentoml.com) with an API token
- A BentoML service ready to deploy (see [BentoML docs](https://docs.bentoml.com))

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-bentoml-bentoml-bentocloud-deployment.git
cd workflow-bentoml-bentoml-bentocloud-deployment
pip install -r requirements.txt
```

### Basic Usage

```bash
# 1. Authenticate
export BENTOML_API_TOKEN="your-api-token"
python scripts/login.py

# 2. Deploy (from your BentoML project directory)
python scripts/deploy.py --name my-service --instance-type cpu.1 --scaling-min 1 --scaling-max 3

# 3. Invoke
python scripts/invoke.py --deployment my-service --method predict --input '{"text": "Hello"}'

# 4. Clean up
python scripts/cleanup.py my-service
```

---

## Project Structure

```
workflow-bentoml-bentoml-bentocloud-deployment/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── deployment.yaml          # Example deployment configuration
├── src/
│   ├── __init__.py
│   ├── auth/                    # Authentication & context management
│   │   ├── __init__.py
│   │   ├── login.py             # Login via token or interactive prompt
│   │   └── context.py           # Multi-context switching
│   ├── config/                  # Configuration loading & validation
│   │   ├── __init__.py
│   │   └── deployment_config.py # YAML config builder
│   ├── deployment/              # Deploy & lifecycle operations
│   │   ├── __init__.py
│   │   ├── deploy.py            # Service deployment (create)
│   │   └── lifecycle.py         # Get, list, update, terminate, delete
│   ├── client/                  # Endpoint invocation
│   │   ├── __init__.py
│   │   └── invoker.py           # Sync/async HTTP clients
│   └── management/              # Status monitoring & cleanup
│       ├── __init__.py
│       ├── status.py            # Status polling, wait-until-ready
│       └── cleanup.py           # Terminate-and-delete, batch cleanup
├── scripts/                     # CLI entry points
│   ├── login.py                 # Authenticate with BentoCloud
│   ├── deploy.py                # Deploy a service
│   ├── invoke.py                # Call a deployment endpoint
│   ├── manage.py                # List / status / update / terminate / delete
│   └── cleanup.py               # Terminate and delete deployments
└── examples/
    ├── simple_deploy.py         # End-to-end example
    └── deploy_with_config.py    # Config-file-driven deployment
```

**Why this structure?** The workflow maps directly to the BentoCloud deployment lifecycle: authenticate, configure, deploy, invoke, manage, clean up. Each concern is isolated into its own module under `src/`, with thin CLI scripts in `scripts/` that compose them. This makes it straightforward to use individual pieces from your own code or CI/CD pipelines.

---

## Configuration

Deployments can be configured three ways:

1. **CLI flags** — inline on the command line
2. **YAML file** — version-controlled configuration
3. **Python API** — programmatic control

### YAML Configuration

See [`config/deployment.yaml`](config/deployment.yaml) for a fully commented example.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `name` | Deployment name | Auto-generated |
| `instance_type` | Compute type (`cpu.1`, `gpu.l4.1`, `gpu.a100.1`, etc.) | Cluster default |
| `scaling_min` | Minimum replica count (0 = scale-to-zero) | `1` |
| `scaling_max` | Maximum replica count | `1` |
| `access_authorization` | Require API token for endpoint access | `false` |
| `envs` | Environment variables list | `[]` |
| `secrets` | Secret names to inject | `[]` |
| `services` | Per-service config (distributed deployments) | — |

---

## Detailed Usage

### Step 1: Authenticate

```bash
# Option A: Environment variable (recommended for CI/CD)
export BENTOML_API_TOKEN="your-token"
python scripts/login.py

# Option B: Pass token directly
python scripts/login.py --api-token "your-token"

# Option C: Interactive browser-based login
python scripts/login.py

# Verify credentials
python scripts/login.py --verify-only
```

### Step 2: Deploy

```bash
# Deploy with inline flags
python scripts/deploy.py \
  --name my-classifier \
  --instance-type gpu.l4.1 \
  --scaling-min 1 \
  --scaling-max 5

# Deploy from a config file
python scripts/deploy.py --config config/deployment.yaml

# Deploy without waiting for readiness
python scripts/deploy.py --name my-svc --no-wait
```

### Step 3: Invoke Endpoints

```bash
# Call an endpoint by deployment name
python scripts/invoke.py \
  --deployment my-classifier \
  --method predict \
  --input '{"text": "classify this sentence"}'

# Call by direct URL
python scripts/invoke.py \
  --url https://my-classifier-abc.us-east-1.bentoml.ai \
  --method predict \
  --input '{"text": "classify this"}'
```

### Step 4: Manage Deployments

```bash
# List all deployments
python scripts/manage.py list

# Get status
python scripts/manage.py status my-classifier

# Update scaling
python scripts/manage.py update my-classifier --scaling-max 10

# Update to a new bento version
python scripts/manage.py update my-classifier --bento my-service:v2
```

### Step 5: Clean Up

```bash
# Terminate and delete a single deployment
python scripts/cleanup.py my-classifier

# Preview batch cleanup (dry run)
python scripts/cleanup.py --prefix staging- --dry-run

# Execute batch cleanup
python scripts/cleanup.py --prefix staging-
```

### Python API

```python
from src.auth.login import login
from src.deployment.deploy import deploy_service
from src.client.invoker import create_client
from src.management.cleanup import terminate_and_delete

# Authenticate
login(api_token="your-token")

# Deploy
deployment = deploy_service(
    name="my-svc",
    instance_type="gpu.l4.1",
    scaling_min=1,
    scaling_max=3,
)

# Invoke
client = create_client(deployment.endpoint_url)
result = client.predict(text="Hello!")

# Clean up
terminate_and_delete("my-svc")
```

---

## Development

### Running Syntax Checks

```bash
python -m py_compile src/auth/login.py
python -m py_compile src/deployment/deploy.py
# ... or check all at once:
find src scripts -name '*.py' -exec python -m py_compile {} +
```

---

## References

- [BentoML GitHub Repository](https://github.com/bentoml/BentoML)
- [BentoML Documentation](https://docs.bentoml.com)
- [BentoCloud Deployment Guide](https://docs.bentoml.com/en/latest/get-started/cloud-deployment.html)
- [BentoCloud Console](https://cloud.bentoml.com)

---

## License

This project is provided under the [MIT License](https://opensource.org/licenses/MIT).
