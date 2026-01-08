"""
Test script for Fraud Detection API

Tests all endpoints to verify functionality.

Usage:
    # Start server first:
    python src/serve.py

    # Then in another terminal:
    python test_api.py
"""

import requests
import json
import pandas as pd
from pathlib import Path


BASE_URL = 'http://localhost:9696'


def test_health():
    """Test health check endpoint."""
    print("\n" + "="*60)
    print("TEST: Health Check")
    print("="*60)

    response = requests.get(f'{BASE_URL}/health')

    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

    assert response.status_code == 200
    assert response.json()['status'] == 'healthy'
    print("✓ Health check passed")


def test_model_info():
    """Test model info endpoint."""
    print("\n" + "="*60)
    print("TEST: Model Info")
    print("="*60)

    response = requests.get(f'{BASE_URL}/model/info')

    print(f"Status Code: {response.status_code}")
    data = response.json()
    print(f"Model Type: {data['model_type']}")
    print(f"Features: {data['n_features']}")
    print(f"Test F1-Score: {data['test_metrics']['f1_score']:.4f}")

    assert response.status_code == 200
    assert 'model_type' in data
    print("✓ Model info passed")


def test_single_prediction():
    """Test single transaction prediction."""
    print("\n" + "="*60)
    print("TEST: Single Prediction")
    print("="*60)

    # Load a sample transaction from test data
    test_df = pd.read_csv('data/processed/test.csv')
    transaction = test_df.drop('is_fraud', axis=1).iloc[0].to_dict()

    print(f"Transaction features: {len(transaction)}")

    response = requests.post(
        f'{BASE_URL}/predict',
        json=transaction
    )

    print(f"Status Code: {response.status_code}")
    data = response.json()
    print(f"Prediction: {data['prediction']} ({'FRAUD' if data['prediction'] else 'LEGITIMATE'})")
    print(f"Probability: {data['fraud_probability']:.1%}")
    print(f"Risk Level: {data['risk_level']}")
    print(f"Recommendation: {data['recommendation']}")

    assert response.status_code == 200
    assert 'prediction' in data
    assert 'fraud_probability' in data
    print("✓ Single prediction passed")


def test_batch_prediction():
    """Test batch predictions."""
    print("\n" + "="*60)
    print("TEST: Batch Prediction")
    print("="*60)

    # Load 10 sample transactions
    test_df = pd.read_csv('data/processed/test.csv')
    transactions = test_df.drop('is_fraud', axis=1).head(10).to_dict('records')

    print(f"Batch size: {len(transactions)} transactions")

    response = requests.post(
        f'{BASE_URL}/predict/batch',
        json={'transactions': transactions}
    )

    print(f"Status Code: {response.status_code}")
    data = response.json()
    print(f"\nSummary:")
    print(f"  Total: {data['summary']['total']}")
    print(f"  Fraud count: {data['summary']['fraud_count']}")
    print(f"  Fraud rate: {data['summary']['fraud_rate']:.1%}")

    print(f"\nFirst 3 predictions:")
    for i, pred in enumerate(data['predictions'][:3]):
        print(f"  {i+1}. Prediction={pred['prediction']}, "
              f"Probability={pred['fraud_probability']:.1%}, "
              f"Risk={pred['risk_level']}")

    assert response.status_code == 200
    assert len(data['predictions']) == 10
    print("✓ Batch prediction passed")


def test_error_handling():
    """Test error handling."""
    print("\n" + "="*60)
    print("TEST: Error Handling")
    print("="*60)

    # Test missing data
    print("\n1. Missing transaction data:")
    response = requests.post(f'{BASE_URL}/predict', json={})
    print(f"   Status: {response.status_code}")
    print(f"   Error: {response.json()['error']}")
    assert response.status_code == 400

    # Test invalid endpoint
    print("\n2. Invalid endpoint:")
    response = requests.get(f'{BASE_URL}/invalid')
    print(f"   Status: {response.status_code}")
    print(f"   Error: {response.json()['error']}")
    assert response.status_code == 404

    print("\n✓ Error handling passed")


def main():
    """Run all tests."""
    print("="*60)
    print("FRAUD DETECTION API - TEST SUITE")
    print("="*60)
    print(f"Base URL: {BASE_URL}")

    try:
        test_health()
        test_model_info()
        test_single_prediction()
        test_batch_prediction()
        test_error_handling()

        print("\n" + "="*60)
        print("ALL TESTS PASSED ✓")
        print("="*60)

    except requests.exceptions.ConnectionError:
        print("\n✗ ERROR: Could not connect to API")
        print("Make sure the server is running:")
        print("  python src/serve.py")
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}")


if __name__ == '__main__':
    main()
