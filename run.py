"""
WebMonitor Pro - Main Entry Point
Professional website monitoring and security analysis tool
"""
from app import create_app
import os

# Create application
app = create_app()

if __name__ == '__main__':
    # Get configuration from environment
    host = os.environ.get('FLASK_HOST', '0.0.0.0')
    port = int(os.environ.get('FLASK_PORT', 5001))
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    print("=" * 60)
    print("🛡️  WebMonitor Pro - Starting...")
    print("=" * 60)
    print(f"Environment: {os.environ.get('FLASK_ENV', 'development')}")
    print(f"Host: {host}")
    print(f"Port: {port}")
    print(f"Debug: {debug}")
    print("=" * 60)
    print(f"Access at: http://localhost:{port}")
    print("=" * 60)
    
    app.run(host=host, port=port, debug=debug)
