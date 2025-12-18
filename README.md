# Edge → Cloud Computer Vision Event Pipeline (K8s + NATS + ECS)

## Overview
I built a real-time event pipeline that simulates the flow of Computer Vision (CV) data from an edge device to a cloud processing service using Kubernetes, NATS messaging, Docker, and AWS ECS.

The goal of this project was to replicate a production-grade architecture similar to what a Kubernetes / Integration Engineer might deploy at a company like Georgia-Pacific.

The pipeline consists of three main components:

- Edge Producer – Simulates an IoT/edge computer vision system
- NATS Messaging Layer – Acts as a high-performance event backbone
- Cloud Processor – Consumes and processes CV events in real time

I completed this project in two phases:

1. Local development and validation using Kubernetes (Minikube)
2. Cloud deployment using AWS ECS with Fargate

## Project Folder Structure

```
edge-to-cloud-cv-pipeline/
├─ k8s/
│  ├─ nats/
│  │  ├─ nats-deployment.yaml
│  │  └─ nats-service.yaml
│  └─ edge-producer.yaml
├─ edge-producer/
│  ├─ app.py
│  ├─ Dockerfile
│  └─ requirements.txt
├─ cloud-processor/
│  ├─ app.py
│  ├─ Dockerfile
│  └─ requirements.txt
├─ README.md
└─ .gitignore
```
## Architecture Overview

The system follows a simple event-driven flow:
```
Edge Producer → NATS → Cloud Processor
```
This mirrors real-world edge-to-cloud CV and IoT architectures where edge devices publish events and cloud services consume them asynchronously.

## Containerization & Docker Phase

Before deploying anything to Kubernetes or ECS, I containerized each component to ensure consistency and portability across environments.

### Building Docker Images
**Edge Producer**
- Used Python 3.11 as the base image
- Installed runtime dependencies via requirements.txt
- Copied application source code into the container
- Configured the container entrypoint to start the producer
```
docker build -t edge-producer ./docker/edge-producer
```
**Cloud Processor**
- Used Python 3.11 as the base image
- Installed dependencies required for NATS consumption
- Configured the container to run the cloud processing service
```
docker build -t cloud-processor ./docker/cloud-processor
```
**NATS**
Used the official NATS image from Docker Hub:
```
docker pull nats:2.10
```
**Local Container Validation**

I validated all containers locally by:
- Ensuring each container started successfully
- Confirming logs were produced as expected
- Verifying message flow between Edge Producer and Cloud Processor via NATS

This ensured all services were production-ready before orchestration.

## Kubernetes Configuration (`k8s/`)

The `k8s/` directory contains all Kubernetes manifests used to deploy the edge-to-cloud computer vision pipeline into a local Kubernetes cluster.
These files define how each component runs, how services discover each other, and how event traffic flows internally.

### k8's Folder Structure
```
k8s/
├─ nats/
│  ├─ nats-deployment.yaml
│  └─ nats-service.yaml
└─ edge-producer.yaml
```

#### `k8s/nats/`

This folder contains the Kubernetes configuration for NATS, which acts as the event backbone between edge and cloud workloads.

---

##### `nats-deployment.yaml`

**Purpose:**

Defines how the NATS server runs inside the Kubernetes cluster.

**What It Does:**

- Deploys the NATS server as a Kubernetes Deployment
- Ensures automatic restart if the pod fails
- Uses the official nats:2.10 container image
- Exposes container ports:
  - 4222 – client connections (publish/subscribe)
  - 8222 – monitoring endpoint

**Why It Matters:**

NATS must be highly available and resilient, since it is the central integration point for all services in the pipeline.

---

##### `nats-service.yaml`

**Purpose:**

Provides a stable network endpoint for NATS inside the cluster.

**What It Does:**
- Creates a ClusterIP Service
- Assigns a stable DNS name: nats
- Routes internal traffic to the NATS pod

**Why It Matters:**
- Kubernetes pods are ephemeral
- The Service ensures Edge Producers can reliably connect using:
nats://nats:4222
- No hardcoded IPs, no brittle networking

---

##### `k8s/edge-producer.yaml`

**Purpose:**
Deploys the Edge Producer application into Kubernetes.

**What It Does:**
Creates a Deployment for the Edge Producer container
Runs the container continuously, generating and publishing CV events to NATS
Connects to NATS using the service DNS name (nats)

**Why It Matters:**
This simulates real-world edge workloads continuously performing inference and pushing events upstream to a central platform.

---

## Local Kubernetes Phase (Minikube)

**Cluster Setup**

I installed Minikube and Docker Desktop, started a local Kubernetes cluster, and verified node availability:
```
minikube start
kubectl get nodes
```
**Deploying NATS**

I created Kubernetes manifests for the NATS Deployment and Service and applied them:
```
kubectl apply -f k8s/nats/
kubectl get pods -w
```
**Deploying Edge Producer**

I deployed the Edge Producer using its Kubernetes manifest:
```
kubectl apply -f k8s/edge-producer.yaml
kubectl get pods -w
```

**Local Messaging Validation**

I confirmed that:
- The Edge Producer generated CV events
- The Cloud Processor consumed events from NATS
- Messages flowed correctly by inspecting pod logs

## Application Breakdown
This project consists of three core applications that together simulate an edge-to-cloud computer vision event pipeline.
Each application has a clearly defined responsibility and communicates through an event-driven architecture.

**Edge Producer (`edge-producer/`)**

**What It Is:** Simulates a computer vision system at the edge.

**Why It Exists:** Represents edge behavior in real-world industrial environments:
- Perform inference close to cameras/sensors
- Generate structured events
- Publish events upstream

**What It Does:**
- Generates CV inference events periodically
- Publishes events to NATS
- Acts as the pipeline producer

**Example Event:**
```
{
  "camera_id": "cam-01",
  "timestamp": "2025-12-18T14:03:22Z",
  "object_detected": "box",
  "confidence": 0.94
}
```
**Key Files:** `app.py`, `requirements.txt`, `Dockerfile`
**Architectural Role:** Edge event producer — generates data without knowing who consumes it.

**Cloud Processor (`cloud-processor/`)**

**What It Is:** Cloud-based consumer for CV events.

**Why It Exists:** Simulates cloud analytics/processing workloads.

**What It Does:**
- Subscribes to NATS topics
- Receives and logs CV events
- Demonstrates event-driven processing
**Key Files:** `app.py`, `requirements.txt, `Dockerfile`
**Architectural Role:** Cloud event consumer — reacts to events independently of source.

**NATS Messaging Layer (`k8s/nats/`)**

**What It Is:** Event backbone for the pipeline.
**Why It Exists:** Provides:
- Loose coupling
- High throughput / low latency
- Simple pub/sub semantics
- Scalability across edge and cloud

**What It Does:** Receives messages from Edge Producers and routes them to Cloud Processors.
**Key Files:** `deployment.yaml`, `service.yaml`
**Ports:** 4222 (client), 8222 (monitoring)
**Architectural Role:** Event broker / integration layer — the system’s nervous system.

## Preparing Images for AWS
After local validation, I tagged and pushed all images to AWS ECR:
- `edge-producer:latest`
- `cloud-processor:latest`
- `nats:2.10`

## AWS ECS Phase

### ECS Cluster Setup
I created an ECS cluster using AWS Fargate, enabling serverless container execution.

### ECS Task Definitions
Task definitions were created for:
- Edge Producer
- Cloud Processor
- NATS

Each task included CPU, memory, networking, and CloudWatch logging configuration.

### ECS Services & Validation
I deployed each task as an ECS service and validated the pipeline by:
- Checking CloudWatch logs for Edge Producer events
- Confirming Cloud Processor message consumption
- Reviewing NATS logs (optional)

## Outcome
Successfully built and validated a full edge-to-cloud CV pipeline, demonstrating:
- Docker containerization
- Kubernetes orchestration
- Event-driven messaging with NATS
- Cloud deployment on AWS ECS/Fargate
- Real-time CV event flow

## Optional Enhancements
- CloudWatch metrics and alarms
- Event persistence to S3 or a database
- CI/CD pipelines for automated builds and deployments
- Retry logic, error handling, and autoscaling

## Tech Stack & Tools
- Kubernetes (Minikube)
- Docker & Docker Desktop
- NATS Messaging
- AWS ECS (Fargate)
- AWS ECR
- CloudWatch Logs
- Python 3.11
