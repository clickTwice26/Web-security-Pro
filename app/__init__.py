"""
WebMonitor Pro - Application Factory
"""
from flask import Flask
from config import get_config
import os


def create_app(config_name=None):
    """Application factory pattern"""
    
    # Create Flask app
    app = Flask(__name__,
                template_folder='templates',
                static_folder='static')
    
    # Load configuration
    config_name = config_name or os.environ.get('FLASK_ENV', 'development')
    config_class = get_config(config_name)
    app.config.from_object(config_class)
    
    # Setup logging
    from app.utils.logger import setup_logging
    setup_logging(app)
    
    # Register blueprints
    from app.blueprints.main import main_bp
    from app.blueprints.api import api_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Error handlers
    register_error_handlers(app)
    
    return app


def register_error_handlers(app):
    """Register error handlers"""
    
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Resource not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f'Internal error: {error}')
        return {'error': 'Internal server error'}, 500
    
    @app.errorhandler(429)
    def ratelimit_handler(error):
        return {'error': 'Rate limit exceeded. Please try again later.'}, 429
