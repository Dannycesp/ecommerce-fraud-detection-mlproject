"""
E-Commerce Fraud Detection - Flask API Service

REST API for fraud detection predictions with web interface.

Usage:
    python src/serve.py

Endpoints:
    GET  /                - Web UI (interactive interface)
    GET  /health          - Health check
    POST /predict         - Single transaction prediction
    POST /predict/batch   - Batch predictions
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import traceback
import logging
import os
from pathlib import Path

from predict import load_model, predict_fraud

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Global model and metadata (loaded once at startup)
model = None
metadata = None


def initialize_model():
    """Load model at startup."""
    global model, metadata
    try:
        logger.info("Loading fraud detection model...")
        model, metadata = load_model()
        logger.info(f"✓ Model loaded successfully: {metadata['model_type']}")
        logger.info(f"  Test F1-Score: {metadata['test_f1']:.4f}")
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        raise


@app.route('/', methods=['GET'])
def index():
    """
    Serve the interactive web UI.

    Returns:
        HTML interface for fraud detection testing
    """
    # Get path to index.html (one level up from src/)
    html_path = Path(__file__).parent.parent / 'index.html'

    if not html_path.exists():
        logger.warning(f"index.html not found at {html_path}")
        return jsonify({
            'error': 'Web UI not available',
            'message': 'index.html not found',
            'api_endpoints': [
                'GET /health',
                'POST /predict',
                'POST /predict/batch',
                'GET /model/info'
            ]
        }), 404

    return send_file(html_path)


@app.route('/health', methods=['GET'])
def health():
    """
    Health check endpoint.

    Returns:
        200: Service is healthy
        503: Service is unavailable (model not loaded)
    """
    if model is None:
        return jsonify({
            'status': 'unhealthy',
            'error': 'Model not loaded'
        }), 503

    return jsonify({
        'status': 'healthy',
        'model': metadata['model_type'],
        'features': metadata['n_features'],
        'version': '1.0.0'
    }), 200


@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict fraud for a single transaction.

    Request body (JSON):
        {
            "transaction_amount": 150.50,
            "shipping_distance_km": 25.3,
            "cvv_result": 1,
            ...
        }

    Response (JSON):
        {
            "prediction": 0,                    // 0=legitimate, 1=fraud
            "fraud_probability": 0.15,          // 0-1
            "risk_level": "low",                // low/medium/high/critical
            "recommendation": "approve"         // approve/review/decline
        }
    """
    try:
        # Get transaction data
        transaction = request.get_json()

        if not transaction:
            return jsonify({
                'error': 'No transaction data provided'
            }), 400

        # Validate required fields
        if not isinstance(transaction, dict):
            return jsonify({
                'error': 'Transaction must be a JSON object'
            }), 400

        # Make prediction
        logger.info(f"Predicting fraud for transaction with {len(transaction)} features")
        prediction, probability, risk_level = predict_fraud(transaction, model, metadata)

        # Business recommendation
        if probability < 0.3:
            recommendation = 'approve'
        elif probability < 0.7:
            recommendation = 'review'
        else:
            recommendation = 'decline'

        response = {
            'prediction': prediction,
            'fraud_probability': round(probability, 4),
            'risk_level': risk_level,
            'recommendation': recommendation
        }

        logger.info(f"Prediction: {prediction} (prob={probability:.2%}, risk={risk_level})")

        return jsonify(response), 200

    except ValueError as e:
        # Feature validation errors
        logger.warning(f"Validation error: {e}")
        return jsonify({
            'error': 'Invalid features',
            'details': str(e)
        }), 400

    except Exception as e:
        # Unexpected errors
        logger.error(f"Prediction error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            'error': 'Prediction failed',
            'details': str(e)
        }), 500


@app.route('/predict/batch', methods=['POST'])
def predict_batch():
    """
    Predict fraud for multiple transactions.

    Request body (JSON):
        {
            "transactions": [
                {"transaction_amount": 150.50, ...},
                {"transaction_amount": 200.00, ...}
            ]
        }

    Response (JSON):
        {
            "predictions": [
                {"prediction": 0, "fraud_probability": 0.15, "risk_level": "low"},
                {"prediction": 1, "fraud_probability": 0.92, "risk_level": "critical"}
            ],
            "summary": {
                "total": 2,
                "fraud_count": 1,
                "fraud_rate": 0.5
            }
        }
    """
    try:
        # Get transactions
        data = request.get_json()

        if not data or 'transactions' not in data:
            return jsonify({
                'error': 'Request must contain "transactions" array'
            }), 400

        transactions = data['transactions']

        if not isinstance(transactions, list):
            return jsonify({
                'error': 'Transactions must be an array'
            }), 400

        if len(transactions) == 0:
            return jsonify({
                'error': 'No transactions provided'
            }), 400

        if len(transactions) > 1000:
            return jsonify({
                'error': 'Maximum 1000 transactions per batch'
            }), 400

        # Predict each transaction
        logger.info(f"Batch prediction for {len(transactions)} transactions")
        predictions = []

        for i, transaction in enumerate(transactions):
            try:
                prediction, probability, risk_level = predict_fraud(transaction, model, metadata)

                predictions.append({
                    'index': i,
                    'prediction': prediction,
                    'fraud_probability': round(probability, 4),
                    'risk_level': risk_level
                })
            except Exception as e:
                # Individual transaction error
                predictions.append({
                    'index': i,
                    'error': str(e)
                })

        # Summary statistics
        fraud_count = sum(1 for p in predictions if p.get('prediction') == 1)
        summary = {
            'total': len(transactions),
            'fraud_count': fraud_count,
            'fraud_rate': round(fraud_count / len(transactions), 4) if transactions else 0,
            'errors': sum(1 for p in predictions if 'error' in p)
        }

        logger.info(f"Batch complete: {summary}")

        return jsonify({
            'predictions': predictions,
            'summary': summary
        }), 200

    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            'error': 'Batch prediction failed',
            'details': str(e)
        }), 500


@app.route('/model/info', methods=['GET'])
def model_info():
    """
    Get model information and metadata.

    Returns:
        Model details, parameters, and performance metrics
    """
    if model is None:
        return jsonify({
            'error': 'Model not loaded'
        }), 503

    return jsonify({
        'model_type': metadata['model_type'],
        'parameters': metadata['parameters'],
        'cv_f1_score': metadata['cv_f1'],
        'test_metrics': {
            'f1_score': metadata['test_f1'],
            'precision': metadata['test_precision'],
            'recall': metadata['test_recall']
        },
        'n_features': metadata['n_features'],
        'features': metadata['features'],
        'random_state': metadata['random_state']
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        'error': 'Endpoint not found',
        'available_endpoints': [
            'GET /health',
            'POST /predict',
            'POST /predict/batch',
            'GET /model/info'
        ]
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {error}")
    return jsonify({
        'error': 'Internal server error'
    }), 500


def main():
    """Run Flask development server."""
    # Load model at startup
    initialize_model()

    # Start server
    host = '0.0.0.0'  # Accept connections from any IP
    port = int(os.getenv('PORT', 9696))  # Use PORT from environment (Render) or default 9696

    logger.info(f"Starting fraud detection API on http://{host}:{port}")
    logger.info("Available endpoints:")
    logger.info("  GET  /                - Web UI (interactive interface)")
    logger.info("  GET  /health          - Health check")
    logger.info("  POST /predict         - Single prediction")
    logger.info("  POST /predict/batch   - Batch predictions")
    logger.info("  GET  /model/info      - Model metadata")

    app.run(host=host, port=port, debug=False)


if __name__ == '__main__':
    main()
