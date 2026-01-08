"""E-Commerce Fraud Detection Package."""

from .predict import predict_fraud, load_model, predict_batch

__version__ = '1.0.0'
__all__ = ['predict_fraud', 'load_model', 'predict_batch']
