# API Testing Guide

**Live Render API**: https://ecommerce-fraud-detection-mlproject.onrender.com
**Local Docker**: http://localhost:9696

---

## Quick Start

### Test Render Deployment (Live Cloud)
```bash
# Run automated test script
./test_render.sh https://ecommerce-fraud-detection-mlproject.onrender.com

# Or test local Docker
./test_render.sh http://localhost:9696
```

### Start Local Docker Container
```bash
# Build image (if not already built)
docker build -t fraud-detection:latest .

# Run container
docker run -d --rm -p 9696:9696 --name fraud-api fraud-detection:latest

# Check logs
docker logs fraud-api

# Stop container
docker stop fraud-api
```

---

## Testing Methods

### 1. Web Browser (Easiest - No Tools Required)

**Health Check**:
Open in browser: https://ecommerce-fraud-detection-mlproject.onrender.com/health

**Model Info**:
Open in browser: https://ecommerce-fraud-detection-mlproject.onrender.com/model/info

**Root Endpoint** (will show "Not Found" - this is correct):
https://ecommerce-fraud-detection-mlproject.onrender.com/

---

### 2. cURL (Command Line)

#### Health Check
```bash
curl https://ecommerce-fraud-detection-mlproject.onrender.com/health
```

**Expected Response**:
```json
{
  "status": "healthy",
  "model": "XGBoost",
  "features": 56,
  "version": "1.0.0"
}
```

#### Model Info
```bash
curl https://ecommerce-fraud-detection-mlproject.onrender.com/model/info
```

**Expected Response**:
```json
{
  "model_type": "XGBoost",
  "cv_f1_score": 0.8129,
  "test_metrics": {
    "f1_score": 0.8189,
    "precision": 0.8442,
    "recall": 0.7950
  },
  "n_features": 56,
  "features": ["user_id", "account_age_days", ...],
  "random_state": 42
}
```

#### Single Prediction (Legitimate Transaction)
```bash
curl -X POST https://ecommerce-fraud-detection-mlproject.onrender.com/predict \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 12345,
    "account_age_days": 365,
    "total_transactions_user": 50,
    "avg_amount_user": 75.5,
    "amount": 85.0,
    "promo_used": 0,
    "avs_match": 1,
    "cvv_result": 1,
    "three_ds_flag": 1,
    "shipping_distance_km": 15.5,
    "is_distant_shipping": 0,
    "distance_amount_interaction": 1317.5,
    "log_shipping_distance": 2.74,
    "log_amount": 4.44,
    "amount_zscore": 0.5,
    "is_high_amount": 0,
    "amount_to_avg_ratio": 1.13,
    "security_score": 3,
    "no_security_checks": 0,
    "all_security_passed": 1,
    "is_new_account": 0,
    "log_account_age": 5.9,
    "is_high_risk_country": 0,
    "is_cross_border": 0,
    "is_web_channel": 0,
    "web_high_amount": 0,
    "hour": 14,
    "day_of_week": 2,
    "is_weekend": 0,
    "is_odd_hour": 0,
    "channel_web": 0,
    "merchant_category_fashion": 1,
    "merchant_category_gaming": 0,
    "merchant_category_grocery": 0,
    "merchant_category_travel": 0,
    "country_ES": 0,
    "country_FR": 0,
    "country_GB": 0,
    "country_IT": 0,
    "country_NL": 0,
    "country_PL": 0,
    "country_RO": 0,
    "country_TR": 0,
    "country_US": 1,
    "bin_country_ES": 0,
    "bin_country_FR": 0,
    "bin_country_GB": 0,
    "bin_country_IT": 0,
    "bin_country_NL": 0,
    "bin_country_PL": 0,
    "bin_country_RO": 0,
    "bin_country_TR": 0,
    "bin_country_US": 1,
    "account_maturity_young": 0,
    "account_maturity_established": 1,
    "account_maturity_veteran": 0
  }'
```

**Expected Response**:
```json
{
  "prediction": 0,
  "fraud_probability": 0.0000,
  "risk_level": "low",
  "recommendation": "approve"
}
```

#### High-Risk Prediction (Fraudulent Transaction)
```bash
curl -X POST https://ecommerce-fraud-detection-mlproject.onrender.com/predict \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 99999,
    "account_age_days": 5,
    "total_transactions_user": 1,
    "avg_amount_user": 500.0,
    "amount": 999.0,
    "promo_used": 0,
    "avs_match": 0,
    "cvv_result": 0,
    "three_ds_flag": 0,
    "shipping_distance_km": 500.0,
    "is_distant_shipping": 1,
    "distance_amount_interaction": 499500.0,
    "log_shipping_distance": 6.21,
    "log_amount": 6.91,
    "amount_zscore": 3.5,
    "is_high_amount": 1,
    "amount_to_avg_ratio": 2.0,
    "security_score": 0,
    "no_security_checks": 1,
    "all_security_passed": 0,
    "is_new_account": 1,
    "log_account_age": 1.61,
    "is_high_risk_country": 1,
    "is_cross_border": 1,
    "is_web_channel": 1,
    "web_high_amount": 1,
    "hour": 3,
    "day_of_week": 6,
    "is_weekend": 1,
    "is_odd_hour": 1,
    "channel_web": 1,
    "merchant_category_fashion": 0,
    "merchant_category_gaming": 1,
    "merchant_category_grocery": 0,
    "merchant_category_travel": 0,
    "country_ES": 0,
    "country_FR": 0,
    "country_GB": 0,
    "country_IT": 0,
    "country_NL": 0,
    "country_PL": 0,
    "country_RO": 1,
    "country_TR": 0,
    "country_US": 0,
    "bin_country_ES": 0,
    "bin_country_FR": 0,
    "bin_country_GB": 0,
    "bin_country_IT": 0,
    "bin_country_NL": 0,
    "bin_country_PL": 0,
    "bin_country_RO": 0,
    "bin_country_TR": 1,
    "bin_country_US": 0,
    "account_maturity_young": 1,
    "account_maturity_established": 0,
    "account_maturity_veteran": 0
  }'
```

**Expected Response**:
```json
{
  "prediction": 1,
  "fraud_probability": 0.9978,
  "risk_level": "critical",
  "recommendation": "decline"
}
```

---

### 3. Python Requests

```python
import requests
import json

# Base URL
BASE_URL = "https://ecommerce-fraud-detection-mlproject.onrender.com"

# Test health check
response = requests.get(f"{BASE_URL}/health")
print("Health:", response.json())

# Test prediction
transaction = {
    "user_id": 12345,
    "account_age_days": 365,
    "amount": 85.0,
    # ... (all 56 features)
}

response = requests.post(f"{BASE_URL}/predict", json=transaction)
result = response.json()

print(f"Prediction: {result['prediction']}")
print(f"Probability: {result['fraud_probability']:.2%}")
print(f"Risk Level: {result['risk_level']}")
print(f"Recommendation: {result['recommendation']}")
```

**Or use test data**:
```python
import pandas as pd
import requests

# Load test data
df = pd.read_csv('data/processed/test.csv')
transaction = df.drop('is_fraud', axis=1).iloc[0].to_dict()

# Make prediction
response = requests.post(
    'https://ecommerce-fraud-detection-mlproject.onrender.com/predict',
    json=transaction
)

print(response.json())
```

---

### 4. Postman / Insomnia (API Clients)

**Import this collection**:

```json
{
  "info": {
    "name": "Fraud Detection API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "url": "https://ecommerce-fraud-detection-mlproject.onrender.com/health"
      }
    },
    {
      "name": "Model Info",
      "request": {
        "method": "GET",
        "url": "https://ecommerce-fraud-detection-mlproject.onrender.com/model/info"
      }
    },
    {
      "name": "Predict Single",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "url": "https://ecommerce-fraud-detection-mlproject.onrender.com/predict",
        "body": {
          "mode": "raw",
          "raw": "{ ... transaction features ... }"
        }
      }
    }
  ]
}
```

---

### 5. Automated Test Suite

**Run full test suite**:
```bash
# Test Render (live cloud)
python test_api.py https://ecommerce-fraud-detection-mlproject.onrender.com

# Test local Docker
python test_api.py http://localhost:9696

# Test local Flask (no Docker)
python src/serve.py &  # Start server in background
python test_api.py     # Run tests (defaults to localhost:9696)
```

---

## Response Formats

### Prediction Response
```json
{
  "prediction": 0,              // 0 = legitimate, 1 = fraud
  "fraud_probability": 0.0234,  // 0.0 to 1.0
  "risk_level": "low",          // low | medium | high | critical
  "recommendation": "approve"   // approve | review | decline
}
```

### Risk Levels
- **low**: fraud_probability < 0.3 → **approve**
- **medium**: 0.3 ≤ fraud_probability < 0.6 → **review**
- **high**: 0.6 ≤ fraud_probability < 0.9 → **review**
- **critical**: fraud_probability ≥ 0.9 → **decline**

### Batch Prediction Response
```json
{
  "predictions": [
    {
      "index": 0,
      "prediction": 0,
      "fraud_probability": 0.0234,
      "risk_level": "low"
    },
    ...
  ],
  "summary": {
    "total": 100,
    "fraud_count": 15,
    "fraud_rate": 0.15,
    "errors": 0
  }
}
```

---

## Common Issues

### Issue: "Not Found" at root URL
**Solution**: This is correct! The API doesn't have a root endpoint. Use `/health` instead.

### Issue: Render app is slow (30-60 seconds first request)
**Reason**: Free tier Render spins down after 15 minutes of inactivity.
**Solution**: First request wakes it up (called "cold start"). Subsequent requests are fast.

### Issue: 400 Bad Request
**Reason**: Missing or invalid features in transaction JSON.
**Solution**: Ensure all 56 features are provided. Use sample from `data/processed/test.csv`.

### Issue: Docker container not responding
**Check**:
```bash
# Check container is running
docker ps

# Check logs
docker logs fraud-api

# Restart container
docker stop fraud-api
docker run -d --rm -p 9696:9696 --name fraud-api fraud-detection:latest
```

---

## Performance Benchmarks

**Render (Free Tier)**:
- Cold start: 30-60 seconds (first request after 15 min idle)
- Warm: <1 second per request
- Concurrent: Limited on free tier

**Local Docker**:
- Startup: ~2 seconds
- Single prediction: ~50ms
- Batch (100 tx): ~2s

---

## API Endpoints Summary

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/health` | GET | Health check | No |
| `/model/info` | GET | Model metadata | No |
| `/predict` | POST | Single prediction | No |
| `/predict/batch` | POST | Batch predictions | No |

---

## Examples with Real Test Data

```bash
# Test with actual test data
python -c "
import pandas as pd
import requests
import json

df = pd.read_csv('data/processed/test.csv')

# Test 3 transactions
for i in range(3):
    tx = df.drop('is_fraud', axis=1).iloc[i].to_dict()
    actual = df.iloc[i]['is_fraud']

    response = requests.post(
        'https://ecommerce-fraud-detection-mlproject.onrender.com/predict',
        json=tx
    )
    result = response.json()

    print(f'Transaction {i+1}:')
    print(f'  Actual: {\"FRAUD\" if actual else \"LEGIT\"}')
    print(f'  Predicted: {\"FRAUD\" if result[\"prediction\"] else \"LEGIT\"}')
    print(f'  Probability: {result[\"fraud_probability\"]:.2%}')
    print(f'  Risk: {result[\"risk_level\"]}')
    print()
"
```

---

## Web Interface (Optional)

The API does not include a web UI. However, you can:

1. **Use browser** for GET endpoints:
   - https://ecommerce-fraud-detection-mlproject.onrender.com/health
   - https://ecommerce-fraud-detection-mlproject.onrender.com/model/info

2. **Use Postman/Insomnia** for POST endpoints

3. **Create simple HTML form** (example):

```html
<!DOCTYPE html>
<html>
<head>
    <title>Fraud Detection</title>
</head>
<body>
    <h1>Fraud Detection API</h1>
    <form id="fraudForm">
        <textarea id="transaction" rows="20" cols="80" placeholder="Paste transaction JSON here"></textarea>
        <br>
        <button type="submit">Check Fraud</button>
    </form>
    <div id="result"></div>

    <script>
        document.getElementById('fraudForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const tx = JSON.parse(document.getElementById('transaction').value);

            const response = await fetch('https://ecommerce-fraud-detection-mlproject.onrender.com/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(tx)
            });

            const result = await response.json();
            document.getElementById('result').innerHTML = `
                <h2>Result</h2>
                <p>Prediction: ${result.prediction ? 'FRAUD' : 'LEGITIMATE'}</p>
                <p>Probability: ${(result.fraud_probability * 100).toFixed(2)}%</p>
                <p>Risk Level: ${result.risk_level}</p>
                <p>Recommendation: ${result.recommendation}</p>
            `;
        });
    </script>
</body>
</html>
```

---

## Next Steps

- **For sharing**: Use the live Render URL to demonstrate the working API
- **For production**: Add authentication, rate limiting, monitoring
- **For demo**: Use test_render.sh script to show working API
- **For development**: Use local Docker for faster iteration

---

**Questions?** Check logs:
- Render: Dashboard → Logs tab
- Docker: `docker logs fraud-api`
- Local: Console output from `python src/serve.py`
