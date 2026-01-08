"""
E-Commerce Fraud Detection - Training Script

Trains XGBoost classifier with hyperparameter tuning for fraud detection.
Saves the best model and metadata for deployment.

Usage:
    python src/train.py

Output:
    - models/xgboost_fraud_detector.pkl
    - models/model_metadata.pkl
"""

import pandas as pd
import numpy as np
from pathlib import Path
import joblib
import time
from datetime import timedelta

from sklearn.model_selection import StratifiedKFold, GridSearchCV
from sklearn.metrics import (
    f1_score, precision_score, recall_score,
    roc_auc_score, average_precision_score, confusion_matrix
)
from xgboost import XGBClassifier

# Constants
RANDOM_STATE = 42
DATA_DIR = Path('data/processed')
MODELS_DIR = Path('models')


def load_data():
    """Load preprocessed training and test data."""
    print("Loading preprocessed data...")
    train_df = pd.read_csv(DATA_DIR / 'train.csv')
    test_df = pd.read_csv(DATA_DIR / 'test.csv')

    X_train = train_df.drop('is_fraud', axis=1)
    y_train = train_df['is_fraud']
    X_test = test_df.drop('is_fraud', axis=1)
    y_test = test_df['is_fraud']

    print(f"✓ Training: {train_df.shape}")
    print(f"✓ Test: {test_df.shape}")
    print(f"✓ Fraud rate: {y_train.mean() * 100:.2f}% (train), {y_test.mean() * 100:.2f}% (test)")

    return X_train, y_train, X_test, y_test


def train_model(X_train, y_train):
    """
    Train XGBoost with hyperparameter tuning using GridSearchCV.

    Returns:
        best_model: Tuned XGBoost classifier
        best_params: Best hyperparameters found
        cv_score: Cross-validation F1-score
        training_time: Time taken for training (seconds)
    """
    print("\n" + "="*60)
    print("HYPERPARAMETER TUNING")
    print("="*60)

    # Calculate class weight
    scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
    print(f"\nScale pos weight: {scale_pos_weight:.2f}")

    # Hyperparameter grid
    param_grid = {
        'max_depth': [5, 7, 9],
        'learning_rate': [0.05, 0.1, 0.2],
        'n_estimators': [100, 200],
        'min_child_weight': [1, 3, 5]
    }

    n_combinations = np.prod([len(v) for v in param_grid.values()])
    print(f"Grid search: {n_combinations} combinations × 5 folds = {n_combinations * 5} fits\n")

    # GridSearchCV with stratified k-fold
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    grid_search = GridSearchCV(
        XGBClassifier(
            scale_pos_weight=scale_pos_weight,
            random_state=RANDOM_STATE,
            eval_metric='aucpr',
            n_jobs=-1,
            verbosity=0
        ),
        param_grid=param_grid,
        cv=cv,
        scoring='f1',
        n_jobs=-1,
        verbose=2
    )

    # Train
    print("Starting training...")
    start = time.time()
    grid_search.fit(X_train, y_train)
    training_time = time.time() - start

    print(f"\n✓ Training complete: {timedelta(seconds=int(training_time))}")
    print(f"  Avg per fit: {training_time / (n_combinations * 5):.2f}s")

    # Best parameters
    print("\nBest Parameters:")
    for param, value in grid_search.best_params_.items():
        print(f"  {param}: {value}")
    print(f"\nCV F1-Score: {grid_search.best_score_:.4f}")

    return grid_search.best_estimator_, grid_search.best_params_, grid_search.best_score_, training_time


def evaluate_model(model, X_test, y_test):
    """
    Evaluate model on test set.

    Returns:
        metrics: Dictionary of evaluation metrics
    """
    print("\n" + "="*60)
    print("TEST SET EVALUATION")
    print("="*60)

    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]

    # Calculate metrics
    f1 = f1_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_pred_proba)
    pr_auc = average_precision_score(y_test, y_pred_proba)

    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()

    # Display
    print(f"\nMetrics:")
    print(f"  F1:        {f1:.4f}")
    print(f"  Precision: {precision:.4f}")
    print(f"  Recall:    {recall:.4f}")
    print(f"  ROC-AUC:   {roc_auc:.4f}")
    print(f"  PR-AUC:    {pr_auc:.4f}")

    print(f"\nConfusion Matrix:")
    print(f"  TN: {tn:>6,}  FP: {fp:>6,}")
    print(f"  FN: {fn:>6,}  TP: {tp:>6,}")

    fraud_caught = (tp / (tp + fn) * 100) if (tp + fn) > 0 else 0
    false_alarm = (fp / (tn + fp) * 100) if (tn + fp) > 0 else 0

    print(f"\nBusiness Impact:")
    print(f"  Fraud caught: {fraud_caught:.1f}%")
    print(f"  False alarms: {false_alarm:.2f}%")
    print(f"  Missed fraud cost: ${fn * 500:,}")

    return {
        'f1_score': f1,
        'precision': precision,
        'recall': recall,
        'roc_auc': roc_auc,
        'pr_auc': pr_auc,
        'confusion_matrix': cm.tolist()
    }


def save_model(model, params, cv_score, test_metrics, feature_names, training_samples):
    """Save model and metadata."""
    print("\n" + "="*60)
    print("SAVING MODEL")
    print("="*60)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    # Save model
    model_path = MODELS_DIR / 'xgboost_fraud_detector.pkl'
    joblib.dump(model, model_path)
    print(f"\n✓ Model saved: {model_path}")
    print(f"  Size: {model_path.stat().st_size / 1024:.2f} KB")

    # Save metadata
    metadata = {
        'model_type': 'XGBoost',
        'parameters': params,
        'cv_f1_score': cv_score,
        'test_metrics': test_metrics,
        'features': feature_names,
        'n_features': len(feature_names),
        'training_samples': training_samples,
        'random_state': RANDOM_STATE
    }

    metadata_path = MODELS_DIR / 'model_metadata.pkl'
    joblib.dump(metadata, metadata_path)
    print(f"✓ Metadata saved: {metadata_path}")

    # Test loading
    print("\nTesting model loading...")
    loaded_model = joblib.load(model_path)
    print(f"✓ Model loads successfully (type: {type(loaded_model).__name__})")


def main():
    """Main training pipeline."""
    np.random.seed(RANDOM_STATE)

    print("="*60)
    print("E-COMMERCE FRAUD DETECTION - TRAINING PIPELINE")
    print("="*60)

    # Load data
    X_train, y_train, X_test, y_test = load_data()

    # Train with hyperparameter tuning
    best_model, best_params, cv_score, training_time = train_model(X_train, y_train)

    # Evaluate on test set
    test_metrics = evaluate_model(best_model, X_test, y_test)

    # Save model and metadata
    save_model(
        model=best_model,
        params=best_params,
        cv_score=cv_score,
        test_metrics=test_metrics,
        feature_names=list(X_train.columns),
        training_samples=len(X_train)
    )

    print("\n" + "="*60)
    print("TRAINING COMPLETE")
    print("="*60)
    print(f"Total time: {timedelta(seconds=int(training_time))}")
    print(f"Test F1-Score: {test_metrics['f1_score']:.4f}")
    print(f"Model ready for deployment: models/xgboost_fraud_detector.pkl")


if __name__ == '__main__':
    main()
