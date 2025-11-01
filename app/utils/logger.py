"""
Logging configuration for WebMonitor Pro
"""
import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime


def setup_logging(app):
    """Configure application logging"""
    
    # Create logs directory if it doesn't exist
    log_dir = app.config.get('LOG_FILE', 'logs/webmonitor.log')
    log_dir = os.path.dirname(log_dir)
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Set logging level
    log_level = getattr(logging, app.config.get('LOG_LEVEL', 'INFO'))
    
    # Create formatter
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
    )
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        app.config.get('LOG_FILE', 'logs/webmonitor.log'),
        maxBytes=app.config.get('LOG_MAX_BYTES', 10 * 1024 * 1024),
        backupCount=app.config.get('LOG_BACKUP_COUNT', 5)
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(log_level)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(log_level)
    
    # Add handlers to app logger
    app.logger.addHandler(file_handler)
    app.logger.addHandler(console_handler)
    app.logger.setLevel(log_level)
    
    # Log startup
    app.logger.info('=' * 50)
    app.logger.info(f'WebMonitor Pro started at {datetime.now()}')
    app.logger.info(f'Environment: {app.config.get("ENV", "development")}')
    app.logger.info(f'Debug mode: {app.config.get("DEBUG", False)}')
    app.logger.info('=' * 50)


def log_scan(app, url: str, result: str = 'success', duration: float = 0):
    """Log a scan operation"""
    app.logger.info(f'Scan: {url} | Result: {result} | Duration: {duration:.2f}s')


def log_error(app, error: Exception, context: str = ''):
    """Log an error with context"""
    app.logger.error(f'Error in {context}: {str(error)}', exc_info=True)
