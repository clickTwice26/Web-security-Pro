"""
Utility functions for WebMonitor Pro
Common helpers and validators
"""
import re
import validators
from urllib.parse import urlparse
from typing import Optional


def normalize_url(url: str) -> str:
    """Normalize URL to ensure proper format"""
    if not url:
        return ''
    
    url = url.strip()
    
    # Add https:// if no protocol specified
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    return url


def validate_url(url: str) -> tuple[bool, Optional[str]]:
    """
    Validate URL format
    Returns: (is_valid, error_message)
    """
    if not url:
        return False, 'URL is required'
    
    url = normalize_url(url)
    
    if not validators.url(url):
        return False, 'Invalid URL format'
    
    # Check for localhost/private IPs in production
    parsed = urlparse(url)
    hostname = parsed.netloc.split(':')[0]
    
    # Warning for localhost (not error, as it's useful for testing)
    if hostname in ['localhost', '127.0.0.1', '0.0.0.0']:
        return True, None  # Allow but could add warning
    
    return True, None


def format_bytes(bytes_num: int) -> str:
    """Format bytes to human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_num < 1024.0:
            return f"{bytes_num:.2f} {unit}"
        bytes_num /= 1024.0
    return f"{bytes_num:.2f} PB"


def format_time(milliseconds: float) -> str:
    """Format time in milliseconds to readable format"""
    if milliseconds < 1000:
        return f"{milliseconds:.0f}ms"
    else:
        seconds = milliseconds / 1000
        if seconds < 60:
            return f"{seconds:.2f}s"
        else:
            minutes = seconds / 60
            return f"{minutes:.2f}min"


def extract_domain(url: str) -> str:
    """Extract domain from URL"""
    try:
        parsed = urlparse(url if url.startswith('http') else f'https://{url}')
        return parsed.netloc.split(':')[0]
    except:
        return ''


def is_external_url(url: str, base_url: str) -> bool:
    """Check if URL is external to base domain"""
    try:
        base_domain = extract_domain(base_url)
        url_domain = extract_domain(url)
        return base_domain != url_domain
    except:
        return False


def sanitize_input(text: str, max_length: int = 500) -> str:
    """Sanitize user input"""
    if not text:
        return ''
    
    # Remove any HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Remove any script tags content
    text = re.sub(r'<script.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
    
    # Limit length
    text = text[:max_length]
    
    return text.strip()


def calculate_grade(score: int) -> str:
    """Calculate letter grade from numerical score"""
    if score >= 95:
        return 'A+'
    elif score >= 85:
        return 'A'
    elif score >= 75:
        return 'B+'
    elif score >= 70:
        return 'B'
    elif score >= 65:
        return 'C+'
    elif score >= 60:
        return 'C'
    elif score >= 55:
        return 'D+'
    elif score >= 50:
        return 'D'
    else:
        return 'F'


def get_severity_color(severity: str) -> str:
    """Get color code for severity level"""
    colors = {
        'critical': '#dc2626',
        'high': '#ea580c',
        'medium': '#f59e0b',
        'low': '#3b82f6',
        'info': '#6b7280'
    }
    return colors.get(severity.lower(), '#6b7280')


def merge_recommendations(recommendations_lists: list) -> list:
    """Merge multiple recommendation lists and remove duplicates"""
    seen = set()
    merged = []
    
    for rec_list in recommendations_lists:
        for rec in rec_list:
            # Create unique key from issue
            key = rec.get('issue', '')
            if key and key not in seen:
                seen.add(key)
                merged.append(rec)
    
    # Sort by severity
    severity_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3, 'info': 4}
    merged.sort(key=lambda x: severity_order.get(x.get('severity', 'info'), 5))
    
    return merged
