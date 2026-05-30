# AI-Powered Sales Anomaly Detector

## Overview

This project is a full-stack sales anomaly detection application that synergizes statistical time-series analysis with Large Language Model (LLM) contextual interpretation. 

The application automatically parses uploaded sales data, calculates a rolling 30-day z-score to identify statistical outliers (threshold > 2.5), plots the timeline using an interactive Plotly chart, and dynamically constructs a prompt to an LLM to generate a human-readable explanation of why the anomaly occurred.

## Architectural Decisions

This project follows a strict **decoupled frontend-backend architecture** to maximize scalability, testability, and separation of concerns.

1. **Backend (FastAPI)**: Serves as the computational engine. It exposes a `/health` endpoint for container orchestration readiness, and an `/analyze` endpoint that handles data processing (Pandas), outlier detection, Plotly JSON generation, and the LLM API integration.
2. **Frontend (Streamlit)**: Acts entirely as a lightweight presentation layer. It does not perform any data processing. Instead, it uploads the CSV via HTTP POST to the FastAPI backend and renders the returned JSON chart and explanation text.
3. **Containerization (Docker)**: Orchestrated via Docker Compose, running the API and UI concurrently on exposed ports `8000` and `8501`. A custom healthcheck ensures the API is fully ready before the system is marked healthy.
4. **LLM Integration**: Built with graceful fallback capabilities. It first attempts to use Anthropic's Claude API, but seamlessly defaults to a local Ollama instance (like `llama3`) if an API key is not provided, ensuring development and local testing can continue offline.

## Setup Instructions

### Prerequisites
- Docker and Docker Compose installed.
- (Optional) Anthropic API Key or a local instance of Ollama running on your host machine.

### Quick Start

1. **Environment Configuration**:
   The repository includes a `.env.example` file. Copy it to `.env`:
   ```bash
   cp .env.example .env
   ```
   If you are using a local Ollama model instead of Anthropic, you do not need to add an API key. Ensure Ollama is running on your host machine.

2. **Launch the Application**:
   Bring up the entire stack using Docker Compose:
   ```bash
   docker-compose up --build -d
   ```

3. **Verify Health**:
   Wait a few moments, then ensure the container is healthy. You can manually test the API:
   ```bash
   curl http://localhost:8000/health
   ```

4. **Access the Application**:
   Navigate to `http://localhost:8501` in your web browser. Upload the `data/sales_history.csv` seed data provided in this repository and click "Analyze".

## Testing

The core non-framework-dependent statistical logic is fully covered by unit tests.
To run the automated test suite locally:

```bash
pytest tests/
```
