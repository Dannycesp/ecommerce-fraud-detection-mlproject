#!/bin/bash
# Test Fraud Detection API - Works for both local Docker and Render

# Set API URL (change as needed)
API_URL="${1:-https://ecommerce-fraud-detection-mlproject.onrender.com}"

echo "============================================================"
echo "FRAUD DETECTION API - MANUAL TESTING"
echo "============================================================"
echo "API URL: $API_URL"
echo ""

# Test 1: Health Check
echo "============================================================"
echo "TEST 1: Health Check"
echo "============================================================"
echo "Request: GET $API_URL/health"
echo ""
curl -s $API_URL/health | python -m json.tool
echo ""

# Test 2: Model Info
echo "============================================================"
echo "TEST 2: Model Info"
echo "============================================================"
echo "Request: GET $API_URL/model/info"
echo ""
curl -s $API_URL/model/info | python -m json.tool | head -40
echo ""

# Test 3: Single Prediction (Sample Transaction)
echo "============================================================"
echo "TEST 3: Single Prediction"
echo "============================================================"
echo "Request: POST $API_URL/predict"
echo ""

# Sample legitimate transaction
TRANSACTION='{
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

curl -s -X POST $API_URL/predict \
  -H "Content-Type: application/json" \
  -d "$TRANSACTION" | python -m json.tool
echo ""

# Test 4: High-Risk Transaction
echo "============================================================"
echo "TEST 4: High-Risk Prediction"
echo "============================================================"
echo "Request: POST $API_URL/predict (suspicious transaction)"
echo ""

# High-risk transaction
HIGH_RISK='{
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

curl -s -X POST $API_URL/predict \
  -H "Content-Type: application/json" \
  -d "$HIGH_RISK" | python -m json.tool
echo ""

echo "============================================================"
echo "TESTING COMPLETE"
echo "============================================================"
echo ""
echo "Available endpoints:"
echo "  GET  $API_URL/health          - Health check"
echo "  GET  $API_URL/model/info      - Model metadata"
echo "  POST $API_URL/predict         - Single prediction"
echo "  POST $API_URL/predict/batch   - Batch predictions"
echo ""
echo "For web browser testing, open:"
echo "  $API_URL/health"
echo "  $API_URL/model/info"
echo ""
