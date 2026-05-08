# ML/MLOps Engineering Internship - Task 0

This repository contains a minimal MLOps-style batch job that demonstrates reproducibility, observability, and deployment readiness. It processes financial OHLCV data to generate signals based on a rolling mean strategy.

---

## Features

- **Reproducibility**  
  Deterministic runs using a configurable seed and YAML-based parameters.

- **Observability**  
  Detailed Python logging and machine-readable metrics (`metrics.json`).

- **Robustness**  
  Validation for missing files, empty datasets, and malformed CSVs.

- **Dockerized**  
  Fully containerized for one-command execution.

---

## Local Run Instructions

### 1. Environment Setup

Ensure Python 3.9+ is installed. It is recommended to use a virtual environment.

```bash
python -m venv env
source env/bin/activate   # Windows: .\env\Scripts\activate
pip install -r requirements.txt

## Docker Build & Run

The container is self-contained and includes both the dataset and configuration.

### 1. Build the Docker Image

```bash
docker build -t mlops-task .
```

### 2. Run the Container

```bash
docker run --rm mlops-task
```

---

## Example `metrics.json`

### Successful Run

```json
{
  "version": "v1",
  "status": "success",
  "seed": 42,
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.4991,
  "latency_ms": 24
}
```

### Failure Example

```json
{
  "version": "v1",
  "status": "error",
  "error_message": "Missing required column: close"
}
```

---

## Project Structure

```text
.
├── Dockerfile
├── README.md
├── requirements.txt
├── run.py
├── config.yaml
├── data.csv
├── metrics.json
└── run.log
```