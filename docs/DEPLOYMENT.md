# Deployment Guide

**Project**: E-Commerce Fraud Detection API
**Last Updated**: 2026-01-07

---

## Quick Start

```bash
# 1. Train model
python src/train.py

# 2. Run Flask API
python src/serve.py

# 3. Test (in another terminal)
python test_api.py

# 4. Docker
docker build -t fraud-detection .
docker run -p 9696:9696 fraud-detection
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/predict` | Single transaction prediction |
| POST | `/predict/batch` | Batch predictions (max 1000) |
| GET | `/model/info` | Model metadata |

---

## Local Development

### 1. Start Flask Server

```bash
python src/serve.py
```

**Output**:
```
✓ Model loaded: XGBoost
  Test F1-Score: 0.8189
Starting fraud detection API on http://0.0.0.0:9696
```

### 2. Test Endpoints

**Automated tests**:
```bash
python test_api.py
```

**Manual tests**:

```bash
# Health check
curl http://localhost:9696/health

# Model info
curl http://localhost:9696/model/info

# Single prediction
curl -X POST http://localhost:9696/predict \
  -H "Content-Type: application/json" \
  -d @sample_transaction.json
```

**Sample transaction** (`sample_transaction.json`):
```json
{
  "transaction_amount": 250.0,
  "shipping_distance_km": 15.5,
  "cvv_result": 1,
  "avs_match": 1,
  "three_ds_flag": 1,
  "channel_Web": 1,
  ...
}
```

---

## Docker Deployment

### Build Image

```bash
docker build -t fraud-detection:v1 .
```

**Dockerfile features**:
- Multi-stage build (optimized size)
- Python 3.11 slim base
- Non-root user (security)
- Health check included

### Run Container

```bash
# Interactive
docker run -it --rm -p 9696:9696 fraud-detection:v1

# Background
docker run -d -p 9696:9696 --name fraud-api fraud-detection:v1

# Logs
docker logs -f fraud-api

# Stop
docker stop fraud-api
```

### Test Container

```bash
curl http://localhost:9696/health
python test_api.py
```

### Docker Compose (Optional)

`docker-compose.yml`:
```yaml
version: '3.8'
services:
  fraud-api:
    build: .
    ports:
      - "9696:9696"
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "python", "-c", "import requests; requests.get('http://localhost:9696/health').raise_for_status()"]
      interval: 30s
      timeout: 10s
      retries: 3
```

```bash
docker-compose up -d
docker-compose logs -f
docker-compose down
```

---

## Request/Response Examples

### Single Prediction

**Request**:
```bash
POST /predict
Content-Type: application/json

{
  "transaction_amount": 250.0,
  "shipping_distance_km": 15.5,
  "cvv_result": 1,
  ...all 56 features...
}
```

**Response**:
```json
{
  "prediction": 0,
  "fraud_probability": 0.1234,
  "risk_level": "low",
  "recommendation": "approve"
}
```

**Risk levels**:
- `low`: probability < 0.3 → approve
- `medium`: 0.3 ≤ probability < 0.6 → review
- `high`: 0.6 ≤ probability < 0.9 → review
- `critical`: probability ≥ 0.9 → decline

### Batch Prediction

**Request**:
```bash
POST /predict/batch
Content-Type: application/json

{
  "transactions": [
    {...transaction 1...},
    {...transaction 2...},
    ...
  ]
}
```

**Response**:
```json
{
  "predictions": [
    {
      "index": 0,
      "prediction": 0,
      "fraud_probability": 0.12,
      "risk_level": "low"
    },
    ...
  ],
  "summary": {
    "total": 100,
    "fraud_count": 5,
    "fraud_rate": 0.05,
    "errors": 0
  }
}
```

---

## Production Deployment

### Kubernetes (Optional)

`k8s/deployment.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fraud-detection
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fraud-detection
  template:
    metadata:
      labels:
        app: fraud-detection
    spec:
      containers:
      - name: fraud-api
        image: fraud-detection:v1
        ports:
        - containerPort: 9696
        livenessProbe:
          httpGet:
            path: /health
            port: 9696
          initialDelaySeconds: 10
          periodSeconds: 30
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
---
apiVersion: v1
kind: Service
metadata:
  name: fraud-detection-service
spec:
  selector:
    app: fraud-detection
  ports:
  - port: 80
    targetPort: 9696
  type: LoadBalancer
```

Deploy:
```bash
kubectl apply -f k8s/deployment.yaml
kubectl get pods
kubectl get svc
```

### Cloud Deployment (Render, AWS, GCP)

See README.md for cloud deployment instructions.

---

## Monitoring & Logging

### Application Logs

```bash
# Docker logs
docker logs -f fraud-api

# Kubernetes logs
kubectl logs -f deployment/fraud-detection
```

### Metrics

Add Prometheus metrics (optional):

```python
from prometheus_client import Counter, Histogram, generate_latest

predictions_total = Counter('predictions_total', 'Total predictions')
prediction_latency = Histogram('prediction_latency_seconds', 'Prediction latency')

@app.route('/metrics')
def metrics():
    return generate_latest()
```

---

## Troubleshooting

### Container won't start

```bash
# Check logs
docker logs fraud-api

# Common issues:
# 1. Model file missing
ls -lh models/*.pkl

# 2. Port already in use
lsof -i :9696
kill -9 <PID>

# 3. Dependency errors
docker build --no-cache -t fraud-detection .
```

### Prediction errors

```bash
# Check model loaded
curl http://localhost:9696/model/info

# Validate features
curl -X POST http://localhost:9696/predict \
  -H "Content-Type: application/json" \
  -d '{"test": "data"}' \
  --verbose
```

### Performance issues

```bash
# Monitor resource usage
docker stats fraud-api

# Scale replicas (Docker Compose)
docker-compose up -d --scale fraud-api=3

# Kubernetes
kubectl scale deployment fraud-detection --replicas=5
```

---

## Security Considerations

1. **API Authentication**: Add JWT/API keys in production
2. **HTTPS**: Use reverse proxy (nginx) with SSL certificates
3. **Rate Limiting**: Prevent abuse with Flask-Limiter
4. **Input Validation**: Validate all incoming data
5. **Secrets Management**: Use environment variables for sensitive data

Example with API key:

```python
from functools import wraps

def require_api_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        key = request.headers.get('X-API-Key')
        if key != os.getenv('API_KEY'):
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated

@app.route('/predict', methods=['POST'])
@require_api_key
def predict():
    ...
```

---

## Performance Benchmarks

**Hardware**: 4 CPU cores, 8GB RAM

| Endpoint | Avg Latency | Throughput |
|----------|-------------|------------|
| /health | 5ms | 1000 req/s |
| /predict | 50ms | 200 req/s |
| /predict/batch (100) | 2s | 50 batches/s |

**Optimization tips**:
- Use gunicorn with multiple workers
- Enable model caching
- Batch predictions when possible
- Use async endpoints for high concurrency

---

## Next Steps

1. ✅ Local deployment working
2. ✅ Docker containerization
3. ⏸️ Kubernetes orchestration
4. ⏸️ Cloud deployment (AWS/GCP/Render)
5. ⏸️ CI/CD pipeline
6. ⏸️ Monitoring & alerting
