# AccuKnox DevOps Trainee Practical Assessment

**Author:** Abhinay Pilli

## Project Overview

This repository contains the implementation of the AccuKnox DevOps Trainee Practical Assessment.

The project demonstrates Docker containerization, Kubernetes orchestration, secure HTTPS communication, automated CI/CD pipelines, container registry integration, continuous deployment, system health monitoring and application availability monitoring.

## Problem Statement 1: Wisecow Application

### Objectives

- Containerize the Wisecow application using Docker.
- Deploy the application on Kubernetes.
- Expose the application through a Kubernetes Service.
- Implement secure HTTPS communication using TLS.
- Automate Docker image building and publishing using GitHub Actions.
- Implement continuous deployment to a Kubernetes environment.

## Technologies Used

| Technology | Purpose |
|---|---|
| Docker | Application containerization |
| Kubernetes | Container orchestration |
| Minikube | Local Kubernetes cluster |
| kubectl | Kubernetes management |
| NGINX | Reverse proxy and TLS termination |
| OpenSSL | TLS certificate generation |
| GitHub Actions | Automated CI/CD pipeline |
| GitHub Container Registry | Docker image storage |
| PowerShell | Pull-based continuous deployment |
| Python | Application server and monitoring scripts |
| psutil | System resource monitoring |
| requests | HTTP/HTTPS health monitoring |
| Git and GitHub | Version control |

## System Architecture

```mermaid
graph TD;
    U["User or Browser"] -->|HTTPS Port 8443| PF["kubectl Port Forward"];
    PF --> NS["NGINX HTTPS Service"];
    NS --> N["NGINX TLS Reverse Proxy"];
    N -->|Internal HTTP| S["Wisecow ClusterIP Service"];
    S --> P1["Wisecow Pod 1"];
    S --> P2["Wisecow Pod 2"];
    G["GitHub Repository"] --> A["GitHub Actions"];
    A --> T["Build and Test"];
    T --> R["GitHub Container Registry"];
    R --> K["Kubernetes Deployment Verification"];
    K --> C["Successful Workflow"];
    C --> CD["PowerShell CD Script"];
    CD -->|Update Image| D["Kubernetes Deployment"];
    D --> P1;
    D --> P2;
    M["Application Health Checker"] -->|HTTPS Health Check| PF;
    H["System Health Monitor"] --> OS["System Resources"];
```

## Repository Structure

```text
AccuKnox-DevOps-Assessment/
├── .github/
│   └── workflows/
│       └── ci-cd.yaml
├── k8s/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── nginx-configmap.yaml
│   ├── nginx-deployment.yaml
│   └── nginx-service.yaml
├── monitoring/
│   ├── system_health_monitor.py
│   ├── application_health_checker.py
│   └── requirements.txt
├── scripts/
│   └── continuous-deploy.ps1
├── .dockerignore
├── .gitignore
├── Dockerfile
├── server.py
├── wisecow.sh
├── LICENSE
└── README.md
```

## Prerequisites

- Git
- Docker Desktop or Docker Engine
- Minikube
- kubectl
- OpenSSL
- Python 3.12
- PowerShell for the local continuous deployment script

## 1. Clone the Repository

```bash
git clone https://github.com/abhinaypilli88/AccuKnox-DevOps-Assessment.git

cd AccuKnox-DevOps-Assessment
```

## 2. Docker Containerization

Build the Docker image:

```bash
docker build -t wisecow:v3 .
```

Run the application:

```bash
docker run -d --name wisecow-container -p 127.0.0.1:4499:4499 wisecow:v3
```

Access the application:

http://localhost:4499

Verify the health endpoint:

```bash
curl http://localhost:4499/health
```

Expected response:

```text
OK
```

Stop and remove the standalone container:

```bash
docker stop wisecow-container
docker rm wisecow-container
```

### Application Reliability Improvement

The original Wisecow application uses a shell script and Netcat to serve fortune messages generated using fortune and cowsay.

During testing, intermittent connection failures were observed when accessing the application through the reverse proxy.

To improve HTTP reliability, a lightweight Python HTTP server was implemented using ThreadingHTTPServer.

The improved application preserves the original fortune and cowsay functionality while adding:

- Reliable HTTP response handling.
- Concurrent request processing.
- A dedicated /health endpoint.
- Appropriate HTTP response headers.
- Error handling.

The shell implementation is retained in the repository for reference.

## 3. Kubernetes Deployment

Start Minikube:

```bash
minikube start --driver=docker --memory=2048 --cpus=2
```

Load the locally built Docker image:

```bash
minikube image load wisecow:v3
```

Deploy the application:

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

Verify the deployment:

```bash
kubectl rollout status deployment/wisecow-deployment
kubectl get pods
kubectl get services
```

The Kubernetes deployment includes:

- Two application replicas.
- CPU and memory resource requests.
- CPU and memory resource limits.
- Readiness probes.
- Liveness probes.
- ClusterIP service discovery.

## 4. TLS and HTTPS Configuration

Generate a local self-signed TLS certificate.

Using a Bash-compatible terminal:

```bash
mkdir -p certs

openssl req -x509 -nodes -days 365 \
  -newkey rsa:2048 \
  -keyout certs/tls.key \
  -out certs/tls.crt \
  -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```

Create the Kubernetes TLS Secret:

```bash
kubectl create secret tls wisecow-tls \
  --cert=certs/tls.crt \
  --key=certs/tls.key
```

Deploy the NGINX reverse proxy:

```bash
kubectl apply -f k8s/nginx-configmap.yaml
kubectl apply -f k8s/nginx-deployment.yaml
kubectl apply -f k8s/nginx-service.yaml
```

Verify the NGINX deployment:

```bash
kubectl rollout status deployment/wisecow-nginx
```

Enable local HTTPS access:

```bash
kubectl port-forward service/wisecow-https-service 8443:443
```

Access the application:

https://localhost:8443

Verify HTTPS with certificate validation:

```bash
curl --cacert certs/tls.crt https://localhost:8443
```

On Windows PowerShell:

```powershell
curl.exe --cacert certs/tls.crt https://localhost:8443/health
```

Expected response:

```text
OK
```

### TLS Security

- HTTPS communication is encrypted between the client and NGINX.
- TLS 1.2 and TLS 1.3 are supported.
- TLS certificates are stored in a Kubernetes Secret.
- Private keys and certificates are excluded from Git.
- Certificate verification is enabled during automated testing.

The implementation uses TLS termination at NGINX. Internal communication between NGINX and Wisecow uses HTTP.

The self-signed certificate is intended for local development and testing. Browsers may display a trust warning unless the certificate is explicitly trusted.

## 5. GitHub Actions CI/CD Pipeline

The workflow is located at:

.github/workflows/ci-cd.yaml

The pipeline contains three stages.

### Stage 1: Build and Test

- Checkout repository.
- Build Docker image.
- Start application container.
- Verify the health endpoint.
- Verify the Wisecow application response.
- Collect logs and clean up.

### Stage 2: Publish Image

- Authenticate to GitHub Container Registry.
- Build and publish the Docker image.
- Publish latest and commit-SHA image tags.

### Stage 3: Kubernetes Deployment Verification

- Create a temporary Kubernetes cluster using Kind.
- Pull the published Docker image.
- Generate a temporary TLS certificate.
- Deploy the application and NGINX.
- Verify Kubernetes rollout status.
- Validate HTTPS communication.
- Perform repeated application response tests.
- Collect deployment diagnostics.

The temporary CI Kubernetes cluster is used for deployment verification. Persistent local deployment is handled separately by the continuous deployment script.

## 6. GitHub Container Registry

Published container image:

```text
ghcr.io/abhinaypilli88/accuknox-devops-assessment
```

Pull the latest published image:

```bash
docker pull ghcr.io/abhinaypilli88/accuknox-devops-assessment:latest
```

Container package:

https://github.com/abhinaypilli88/AccuKnox-DevOps-Assessment/pkgs/container/accuknox-devops-assessment

Commit-SHA tags are used for version-specific deployments.

## 7. Continuous Deployment

A pull-based continuous deployment script is available at:

scripts/continuous-deploy.ps1

The script:

- Checks GitHub Actions for successful main branch push workflows.
- Validates workflow metadata.
- Identifies the successful commit SHA.
- Compares the published image with the currently deployed image.
- Automatically updates the Minikube deployment.
- Waits for the Kubernetes rollout.
- Attempts to restore the previous image if deployment fails.
- Generates timestamped deployment messages.

Run continuous deployment from PowerShell:

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\scripts\continuous-deploy.ps1 -PollInterval 120
```

Run a single deployment check:

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\scripts\continuous-deploy.ps1 -Once
```

Automatic deployment of a newly published commit-SHA image was successfully tested.

The rollback mechanism is implemented but was not independently failure-tested.

The local Minikube cluster and deployment script must remain running for continuous deployment. This implementation does not require exposing the local Kubernetes API to the public internet.

---

## Problem Statement 2: Python Automation Scripts

### Environment Setup

Windows PowerShell:

```powershell
python -m venv .venv

Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned

.\.venv\Scripts\Activate.ps1

python -m pip install -r monitoring/requirements.txt
```

Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r monitoring/requirements.txt
```

## 8. System Health Monitoring Script

File:

monitoring/system_health_monitor.py

The script monitors:

- CPU utilization.
- Memory utilization.
- Disk utilization.
- Running process count.
- Top five processes by memory consumption.
- Configurable resource thresholds.
- Timestamped warning messages.
- Continuous monitoring.
- Log file generation.

### Default Thresholds

| Resource | Threshold |
|---|---|
| CPU | 80% |
| Memory | 80% |
| Disk | 80% |

Run a single health check:

```bash
python monitoring/system_health_monitor.py --once
```

Run continuous monitoring:

```bash
python monitoring/system_health_monitor.py --interval 5
```

Test warning alerts:

```bash
python monitoring/system_health_monitor.py --once --cpu-threshold 0 --memory-threshold 0 --disk-threshold 0
```

The warning test temporarily lowers thresholds without intentionally increasing system load.

Generated log file:

monitoring/system_health.log

### Linux Compatibility Testing

The script was successfully tested inside a Linux Docker container.

Windows PowerShell command:

```powershell
docker run --rm -v "${PWD}/monitoring:/monitoring" -w /monitoring python:3.12-slim sh -c "pip install --no-cache-dir -r requirements.txt && python system_health_monitor.py --once"
```

This verifies Linux compatibility within a container. Resource and process visibility depends on the container environment and does not represent complete standalone Linux host monitoring.

## 9. Application Health Checker

File:

monitoring/application_health_checker.py

The script provides:

- HTTP and HTTPS availability monitoring.
- HTTP status code validation.
- Application UP and DOWN detection.
- Response time measurement.
- TLS certificate verification.
- Connection error handling.
- Timeout handling.
- Continuous monitoring.
- Timestamped logging.

### Application Status Rules

| Condition | Result |
|---|---|
| HTTP 2xx response | UP |
| Other HTTP status codes | DOWN |
| Connection failure | DOWN |
| Request timeout | DOWN |
| TLS certificate error | DOWN |

Run a single HTTPS health check:

```bash
python monitoring/application_health_checker.py --url https://localhost:8443/health --ca-cert certs/tls.crt --once
```

Run continuous monitoring:

```bash
python monitoring/application_health_checker.py --url https://localhost:8443/health --ca-cert certs/tls.crt --interval 5
```

Single-check exit codes:

- 0: Application UP.
- 1: Application DOWN.

Generated log file:

monitoring/application_health.log

## 10. Testing and Validation

| Test | Result |
|---|---|
| Docker image build | Passed |
| Docker application execution | Passed |
| Kubernetes deployment | Passed |
| Kubernetes service connectivity | Passed |
| TLS certificate verification | Passed |
| Repeated HTTPS requests | Passed |
| GitHub Actions pipeline | Passed |
| GHCR image publishing | Passed |
| Automatic local continuous deployment | Passed |
| CPU monitoring | Passed |
| Memory monitoring | Passed |
| Disk monitoring | Passed |
| Process monitoring | Passed |
| CPU, memory and disk warning alerts | Passed |
| Continuous system monitoring | Passed |
| Linux container compatibility | Passed |
| Application UP detection | Passed |
| Application DOWN detection | Passed |
| Application recovery detection | Passed |
| Continuous application monitoring | Passed |
| Log generation | Passed |
| Graceful monitoring shutdown | Passed |

Application failure and recovery were tested by stopping and restoring local HTTPS port forwarding.

## 11. Security Practices

- TLS-enabled application access.
- Kubernetes Secret for TLS credentials.
- Certificate verification during HTTPS testing.
- GitHub-provided authentication token for GHCR publishing.
- Commit-SHA image tags for version-specific deployment.
- Kubernetes resource limits.
- Kubernetes readiness and liveness probes.
- Sensitive files excluded from version control.
- No hardcoded passwords or personal access tokens.

## 12. Cleanup

Stop active monitoring and port-forwarding processes using Ctrl+C.

Stop the local Kubernetes cluster:

```bash
minikube stop
```

To remove the application resources:

```bash
kubectl delete -f k8s/nginx-service.yaml
kubectl delete -f k8s/nginx-deployment.yaml
kubectl delete -f k8s/nginx-configmap.yaml
kubectl delete -f k8s/service.yaml
kubectl delete -f k8s/deployment.yaml
kubectl delete secret wisecow-tls
```

Run the resource deletion commands while the Kubernetes cluster is running.

## 13. Conclusion

This project demonstrates an end-to-end DevOps workflow covering application containerization, Kubernetes orchestration, secure HTTPS access, automated CI/CD, container registry integration, continuous deployment and Python-based monitoring.

Both problem statements have been implemented and validated through practical testing.

## Acknowledgements

Original Wisecow application:

https://github.com/nyrahul/wisecow

The original project is distributed under the Apache License 2.0. The original LICENSE file is retained.

## Author

Abhinay Pilli

GitHub: https://github.com/abhinaypilli88
