from flask import Flask, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from config import config, Config
from social_auth import social_auth_bp
from social_accounts import social_accounts_bp
from social_posts import social_posts_bp
import os
# Initialize Flask app
app = Flask(__name__)

# Load configuration
config_name = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[config_name])

# Initialize extensions
cors = CORS(app)
db = SQLAlchemy(app)

# Register blueprints
app.register_blueprint(social_auth_bp)
app.register_blueprint(social_accounts_bp)
app.register_blueprint(social_posts_bp)

# Validate social media API configuration
missing_configs = Config.validate_social_media_config()
if missing_configs:
    print(f"Warning: Missing configuration for: {', '.join(missing_configs)}")
    print("Please check your .env file and ensure all required API credentials are set.")

# Create database tables
with app.app_context():
    db.create_all()

# Basic API routes for testing
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Backend server is running'
    })

@app.route('/api/test', methods=['GET'])
def test_endpoint():
    """Test endpoint for frontend-backend connection"""
    return jsonify({
        'message': 'Backend connection successful!',
        'data': {
            'timestamp': '2024-01-01',
            'version': '1.0.0'
        }
    })

@app.route('/')
def home():
    """Home endpoint"""
    return jsonify({
        'message': 'Multi-Social Media API Integration Backend',
        'version': '1.0.0',
        'endpoints': {
            'health': '/api/health',
            'test': '/api/test'
        }
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
