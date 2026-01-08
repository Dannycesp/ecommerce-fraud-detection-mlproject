"""
E-Commerce Fraud Detection - Prediction Script

Loads trained model and makes predictions on new transactions.

Usage:
    from src.predict import predict_fraud, load_model

    # Load model once
    model, metadata = load_model()

    # Predict on new transaction
    transaction = {...}  # Dictionary with transaction features
    prediction, probability, risk_level = predict_fraud(transaction, model, metadata)

Or run as standalone script:
    python src/predict.py
"""

import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from typing import Dict, Tuple, Any


# Constants
MODELS_DIR = Path('models')
MODEL_PATH = MODELS_DIR / 'xgboost_fraud_detector.pkl'
METADATA_PATH = MODELS_DIR / 'model_metadata.pkl'


def load_model() -> Tuple[Any, Dict]:
    """
    Load trained model and metadata.

    Returns:
        model: Trained XGBoost classifier
        metadata: Dictionary with model info (features, parameters, metrics)
    """
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}\nRun 'python src/train.py' first.")

    model = joblib.load(MODEL_PATH)
    metadata = joblib.load(METADATA_PATH)

    print(f"✓ Model loaded: {metadata['model_type']}")
    print(f"  Features: {metadata['n_features']}")
    print(f"  Test F1-Score: {metadata['test_f1']:.4f}")

    return model, metadata


def validate_features(transaction: Dict, expected_features: list) -> pd.DataFrame:
    """
    Validate and prepare transaction features.

    Args:
        transaction: Dictionary with transaction data
        expected_features: List of required feature names

    Returns:
        DataFrame with single row containing transaction features in correct order
    """
    # Check for missing features
    missing = set(expected_features) - set(transaction.keys())
    if missing:
        raise ValueError(f"Missing features: {missing}")

    # Extra features (warning only)
    extra = set(transaction.keys()) - set(expected_features)
    if extra:
        print(f"Warning: Extra features will be ignored: {extra}")

    # Create DataFrame with features in correct order
    df = pd.DataFrame([transaction])
    df = df[expected_features]  # Reorder to match training

    return df


def predict_fraud(
    transaction: Dict,
    model: Any = None,
    metadata: Dict = None
) -> Tuple[int, float, str]:
    """
    Predict if transaction is fraudulent.

    Args:
        transaction: Dictionary with transaction features
        model: Trained model (if None, will load from disk)
        metadata: Model metadata (if None, will load from disk)

    Returns:
        prediction: 0 (legitimate) or 1 (fraud)
        probability: Fraud probability (0-1)
        risk_level: 'low', 'medium', 'high', or 'critical'
    """
    # Load model if not provided
    if model is None or metadata is None:
        model, metadata = load_model()

    # Validate and prepare features
    X = validate_features(transaction, metadata['features'])

    # Predict
    prediction = model.predict(X)[0]
    probability = model.predict_proba(X)[0, 1]

    # Risk level thresholds
    if probability < 0.3:
        risk_level = 'low'
    elif probability < 0.6:
        risk_level = 'medium'
    elif probability < 0.9:
        risk_level = 'high'
    else:
        risk_level = 'critical'

    return int(prediction), float(probability), risk_level


def predict_batch(
    transactions: pd.DataFrame,
    model: Any = None,
    metadata: Dict = None
) -> pd.DataFrame:
    """
    Predict fraud for multiple transactions.

    Args:
        transactions: DataFrame with transaction features
        model: Trained model (if None, will load from disk)
        metadata: Model metadata (if None, will load from disk)

    Returns:
        DataFrame with predictions, probabilities, and risk levels
    """
    # Load model if not provided
    if model is None or metadata is None:
        model, metadata = load_model()

    # Validate features
    missing = set(metadata['features']) - set(transactions.columns)
    if missing:
        raise ValueError(f"Missing features in DataFrame: {missing}")

    # Ensure correct feature order
    X = transactions[metadata['features']]

    # Predict
    predictions = model.predict(X)
    probabilities = model.predict_proba(X)[:, 1]

    # Risk levels
    risk_levels = pd.cut(
        probabilities,
        bins=[0, 0.3, 0.6, 0.9, 1.0],
        labels=['low', 'medium', 'high', 'critical']
    )

    # Create results DataFrame
    results = transactions.copy()
    results['fraud_prediction'] = predictions
    results['fraud_probability'] = probabilities
    results['risk_level'] = risk_levels

    return results


def main():
    """Demo: predict fraud for sample transactions."""
    print("="*60)
    print("E-COMMERCE FRAUD DETECTION - PREDICTION DEMO")
    print("="*60)

    # Load model
    model, metadata = load_model()

    # Load test data
    print("\nLoading test data...")
    test_df = pd.read_csv('data/processed/test.csv')
    X_test = test_df.drop('is_fraud', axis=1)
    y_test = test_df['is_fraud']

    # Predict on first 10 transactions
    print("\nPredicting on first 10 transactions:")
    print("-" * 60)

    for i in range(10):
        transaction = X_test.iloc[i].to_dict()
        actual = y_test.iloc[i]

        prediction, probability, risk_level = predict_fraud(transaction, model, metadata)

        status = "✓ CORRECT" if prediction == actual else "✗ WRONG"
        print(f"\nTransaction {i+1}:")
        print(f"  Actual: {'FRAUD' if actual else 'LEGITIMATE'}")
        print(f"  Predicted: {'FRAUD' if prediction else 'LEGITIMATE'} ({probability:.1%} probability)")
        print(f"  Risk Level: {risk_level.upper()}")
        print(f"  {status}")

    # Batch prediction
    print("\n" + "="*60)
    print("BATCH PREDICTION (first 100 transactions)")
    print("="*60)

    sample = X_test.head(100)
    results = predict_batch(sample, model, metadata)

    print(f"\nTotal transactions: {len(results)}")
    print(f"Predicted fraud: {results['fraud_prediction'].sum()}")
    print(f"Actual fraud: {y_test.head(100).sum()}")

    print("\nRisk Distribution:")
    print(results['risk_level'].value_counts().sort_index())


if __name__ == '__main__':
    main()
