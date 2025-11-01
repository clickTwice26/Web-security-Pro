"""
Configuration Management for WebMonitor Pro
Supports multiple environments: development, production, testing
"""
import os
from datetime import timedelta

class Config:
    """Base configuration"""
    
    # Application settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    APP_NAME = 'WebMonitor Pro'
    VERSION = '2.0.0'
    
    # Security settings
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    
    # CORS settings
    CORS_ORIGINS = ['http://localhost:5001', 'http://127.0.0.1:5001']
    
    # Rate limiting
    RATELIMIT_ENABLED = True
    RATELIMIT_DEFAULT = "100 per hour"
    RATELIMIT_STORAGE_URL = "memory://"
    
    # Scanning settings
    MAX_TIMEOUT = 30
    MAX_REDIRECTS = 10
    USER_AGENT = 'WebMonitor Pro Security Scanner/2.0'
    
    # Logging
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'logs/webmonitor.log'
    LOG_MAX_BYTES = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT = 5
    
    # Cache settings
    CACHE_TYPE = 'simple'
    CACHE_DEFAULT_TIMEOUT = 300
    
    # Advanced security scanning
    ENABLE_PORT_SCAN = False  # Disabled by default for security
    ENABLE_SUBDOMAIN_ENUM = False
    ENABLE_ADVANCED_VULN_SCAN = True
    
    # DNS settings
    DNS_TIMEOUT = 5
    DNS_NAMESERVERS = ['8.8.8.8', '1.1.1.1']  # Google, Cloudflare
    
    # Performance thresholds
    PERF_EXCELLENT = 90
    PERF_GOOD = 70
    PERF_FAIR = 50
    
    # Security score thresholds
    SEC_GRADE_A_PLUS = 95
    SEC_GRADE_A = 85
    SEC_GRADE_B = 70
    SEC_GRADE_C = 60
    SEC_GRADE_D = 50


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False
    LOG_LEVEL = 'DEBUG'
    RATELIMIT_ENABLED = False
    
    # Allow more permissive CORS in dev
    CORS_ORIGINS = ['*']


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    
    # Stricter rate limiting in production
    RATELIMIT_DEFAULT = "50 per hour"
    
    # Production logging
    LOG_LEVEL = 'WARNING'
    
    def __init__(self):
        # Require environment variables in production
        if not os.environ.get('SECRET_KEY'):
            raise ValueError("SECRET_KEY environment variable must be set in production")


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    RATELIMIT_ENABLED = False
    
    # Faster timeouts for testing
    MAX_TIMEOUT = 10
    CACHE_TYPE = 'null'


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(env=None):
    """Get configuration for specified environment"""
    env = env or os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])
