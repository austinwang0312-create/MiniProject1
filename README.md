# Mini-Project 1 — Creator Cloud Studio (hybrid containers + functions)

## Demo Video

Group demo video: https://share.weiyun.com/JswLC6rl


This repo implements the COMP3006J poster submission flow:

**User → presentation → workflow → data (create) → submission event function → processing function → result update function → data (patch) → user views status.**

## Run locally (Docker)

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) (includes Docker Compose).
2. From this folder:

```bash
docker compose up --build
```

1. Open `http://localhost:8080`, submit the form, then review the final status and note.

## Components (six required)


| Component                 | Type                           | Folder                       |
| ------------------------- | ------------------------------ | ---------------------------- |
| Presentation Service      | Container                      | `services/presentation`      |
| Workflow Service          | Container                      | `services/workflow`          |
| Data Service              | Container                      | `services/data`              |
| Submission Event Function | Serverless-style HTTP function | `functions/submission_event` |
| Processing Function       | Serverless-style HTTP function | `functions/processing`       |
| Result Update Function    | Serverless-style HTTP function | `functions/result_update`    |


The three function projects are written as small HTTP handlers (same code shape you would deploy behind HTTP triggers on a serverless platform). In this repo they run as separate containers so you can demo the full chain without a cloud account.

## Alibaba Cloud (optional)

The course PDF **does not** require deployment on Alibaba Cloud. Deliverables listed there are: **source repo link**, **group video (Weiyun link in the report)**, and **individual written report**.

If you **choose** to deploy on Alibaba Cloud for your own demo/report, a typical mapping is:

- **Containers (ACK / ECS + container runtime):** run `presentation`, `workflow`, and `data` (expose only `presentation` to the public internet; keep internal service URLs private).
- **Serverless (Function Compute FC):** deploy the three `functions/`* projects as **HTTP-triggered functions**, then set environment variables on `workflow`, `processing`, and `submission_event` so each URL points at your FC HTTP endpoints instead of the Docker service names.

To automate that from here, a maintainer would need: which products you use (e.g. ACK vs ECS), region/VPC choices, and **non-secret** config plus a safe way to authenticate (you should create cloud resources and credentials yourself rather than sharing long-lived keys in chat).