"""
API Blueprint - Handles all API endpoints
"""
from flask import Blueprint, request, jsonify, current_app
from app.modules.security_scanner import SecurityScanner
from app.modules.performance_analyzer import PerformanceAnalyzer
from app.modules.dns_analyzer import DNSAnalyzer
from app.modules.resource_analyzer import ResourceAnalyzer
from app.utils.helpers import (
    normalize_url, validate_url, format_bytes,
    merge_recommendations, extract_domain
)
from app.utils.logger import log_scan, log_error
import requests
import time

api_bp = Blueprint('api', __name__)


@api_bp.route('/analyze', methods=['POST'])
def analyze():
    """
    Comprehensive website analysis endpoint
    Performs security, performance, DNS, and resource analysis
    """
    start_time = time.time()
    
    try:
        data = request.get_json()
        url = data.get('url', '')
        
        # Validate URL
        url = normalize_url(url)
        is_valid, error = validate_url(url)
        
        if not is_valid:
            current_app.logger.warning(f'Invalid URL submitted: {url}')
            return jsonify({'error': error}), 400
        
        current_app.logger.info(f'Starting analysis for: {url}')
        
        # Initialize analyzers
        security_scanner = SecurityScanner(timeout=current_app.config.get('MAX_TIMEOUT', 30))
        performance_analyzer = PerformanceAnalyzer(timeout=current_app.config.get('MAX_TIMEOUT', 30))
        dns_analyzer = DNSAnalyzer(timeout=current_app.config.get('DNS_TIMEOUT', 5))
        resource_analyzer = ResourceAnalyzer()
        
        # Make initial request
        try:
            response = requests.get(
                url,
                timeout=current_app.config.get('MAX_TIMEOUT', 30),
                headers={'User-Agent': current_app.config.get('USER_AGENT', 'WebMonitor Pro')},
                allow_redirects=True
            )
        except requests.exceptions.Timeout:
            return jsonify({'error': 'Request timed out. Website is too slow or unreachable.'}), 408
        except requests.exceptions.ConnectionError:
            return jsonify({'error': 'Connection failed. Website may be down or unreachable.'}), 503
        except Exception as e:
            log_error(current_app, e, 'initial_request')
            return jsonify({'error': f'Failed to connect: {str(e)}'}), 500
        
        # Run all analyses
        results = {
            'url': url,
            'analyzed_at': time.strftime('%Y-%m-%d %H:%M:%S'),
            'status_code': response.status_code
        }
        
        # Performance analysis
        perf_results = performance_analyzer.analyze(url)
        results['performance'] = perf_results
        
        # Security analysis
        security_results = security_scanner.scan(url, response)
        results['security'] = security_results
        
        # DNS analysis
        dns_results = dns_analyzer.analyze(url)
        results['dns'] = dns_results
        
        # Resource analysis
        if 'text/html' in response.headers.get('Content-Type', ''):
            resource_results = resource_analyzer.analyze(response, url)
            results['resources'] = resource_results
        else:
            results['resources'] = {'error': 'Not an HTML page'}
        
        # HTTP headers
        results['headers'] = dict(response.headers)
        
        # Merge all recommendations
        all_recommendations = []
        if perf_results.get('recommendations'):
            all_recommendations.append(perf_results['recommendations'])
        if security_results.get('vulnerabilities'):
            # Convert vulnerabilities to recommendations format
            vuln_recs = [
                {
                    'type': 'security',
                    'severity': v['severity'],
                    'category': v['category'],
                    'issue': v['issue'],
                    'suggestion': v['recommendation']
                }
                for v in security_results['vulnerabilities']
            ]
            all_recommendations.append(vuln_recs)
        if dns_results.get('recommendations'):
            all_recommendations.append(dns_results['recommendations'])
        if results.get('resources', {}).get('recommendations'):
            all_recommendations.append(results['resources']['recommendations'])
        
        results['all_recommendations'] = merge_recommendations(all_recommendations)
        
        # Calculate overall scores
        results['overall_score'] = {
            'performance': perf_results.get('score', 0),
            'security': security_results.get('score', 0),
            'average': (perf_results.get('score', 0) + security_results.get('score', 0)) / 2
        }
        
        duration = time.time() - start_time
        results['scan_duration'] = round(duration, 2)
        
        log_scan(current_app, url, 'success', duration)
        
        return jsonify(results), 200
        
    except Exception as e:
        log_error(current_app, e, 'analyze_endpoint')
        return jsonify({
            'error': 'An unexpected error occurred during analysis',
            'details': str(e) if current_app.config.get('DEBUG') else None
        }), 500


@api_bp.route('/quick-scan', methods=['POST'])
def quick_scan():
    """Quick scan - only performance and basic security"""
    try:
        data = request.get_json()
        url = normalize_url(data.get('url', ''))
        
        is_valid, error = validate_url(url)
        if not is_valid:
            return jsonify({'error': error}), 400
        
        # Quick performance check
        performance_analyzer = PerformanceAnalyzer(timeout=10)
        perf_results = performance_analyzer.analyze(url)
        
        return jsonify({
            'url': url,
            'performance': perf_results,
            'scan_type': 'quick'
        }), 200
        
    except Exception as e:
        log_error(current_app, e, 'quick_scan')
        return jsonify({'error': str(e)}), 500


@api_bp.route('/security-only', methods=['POST'])
def security_only():
    """Security-focused scan"""
    try:
        data = request.get_json()
        url = normalize_url(data.get('url', ''))
        
        is_valid, error = validate_url(url)
        if not is_valid:
            return jsonify({'error': error}), 400
        
        # Fetch the URL
        response = requests.get(url, timeout=30)
        
        # Security scan
        security_scanner = SecurityScanner()
        security_results = security_scanner.scan(url, response)
        
        return jsonify({
            'url': url,
            'security': security_results,
            'scan_type': 'security_only'
        }), 200
        
    except Exception as e:
        log_error(current_app, e, 'security_only')
        return jsonify({'error': str(e)}), 500


@api_bp.route('/dns-only', methods=['POST'])
def dns_only():
    """DNS-focused analysis"""
    try:
        data = request.get_json()
        url = normalize_url(data.get('url', ''))
        
        is_valid, error = validate_url(url)
        if not is_valid:
            return jsonify({'error': error}), 400
        
        # DNS analysis
        dns_analyzer = DNSAnalyzer()
        dns_results = dns_analyzer.analyze(url)
        
        return jsonify({
            'url': url,
            'dns': dns_results,
            'scan_type': 'dns_only'
        }), 200
        
    except Exception as e:
        log_error(current_app, e, 'dns_only')
        return jsonify({'error': str(e)}), 500
