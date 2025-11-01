from flask import Flask, render_template, request, jsonify
import requests
import time
import ssl
import socket
import dns.resolver
from urllib.parse import urlparse
from datetime import datetime
import json
import re
from bs4 import BeautifulSoup
import validators

app = Flask(__name__)

# Utility functions for monitoring
def check_website_performance(url):
    """Check website performance metrics"""
    try:
        # Ensure URL has protocol
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        results = {
            'url': url,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'dns_lookup': None,
            'tcp_connection': None,
            'tls_handshake': None,
            'response_time': None,
            'total_time': None,
            'status_code': None,
            'content_size': None,
            'resources': [],
            'errors': []
        }
        
        start_total = time.time()
        
        # DNS Lookup
        try:
            dns_start = time.time()
            parsed = urlparse(url)
            socket.gethostbyname(parsed.netloc)
            results['dns_lookup'] = round((time.time() - dns_start) * 1000, 2)
        except Exception as e:
            results['errors'].append(f"DNS Lookup Error: {str(e)}")
        
        # HTTP Request with timing
        try:
            response_start = time.time()
            response = requests.get(url, timeout=30, allow_redirects=True)
            response_time = round((time.time() - response_start) * 1000, 2)
            
            results['response_time'] = response_time
            results['status_code'] = response.status_code
            results['content_size'] = len(response.content)
            results['total_time'] = round((time.time() - start_total) * 1000, 2)
            
            # Parse HTML to find resources
            if 'text/html' in response.headers.get('Content-Type', ''):
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Find scripts
                scripts = soup.find_all('script', src=True)
                for script in scripts[:10]:  # Limit to 10
                    results['resources'].append({
                        'type': 'script',
                        'src': script.get('src')
                    })
                
                # Find stylesheets
                links = soup.find_all('link', rel='stylesheet')
                for link in links[:10]:  # Limit to 10
                    results['resources'].append({
                        'type': 'stylesheet',
                        'src': link.get('href')
                    })
                
                # Find images
                images = soup.find_all('img', src=True)
                for img in images[:10]:  # Limit to 10
                    results['resources'].append({
                        'type': 'image',
                        'src': img.get('src')
                    })
                    
        except requests.exceptions.Timeout:
            results['errors'].append("Request timed out after 30 seconds")
        except requests.exceptions.ConnectionError as e:
            results['errors'].append(f"Connection Error: {str(e)}")
        except Exception as e:
            results['errors'].append(f"Request Error: {str(e)}")
        
        return results
        
    except Exception as e:
        return {
            'url': url,
            'errors': [f"General Error: {str(e)}"]
        }

def check_security(url):
    """Check security features of the website"""
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            
        results = {
            'url': url,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'https_enabled': url.startswith('https://'),
            'ssl_valid': None,
            'ssl_expiry': None,
            'ssl_issuer': None,
            'security_headers': {},
            'vulnerabilities': [],
            'recommendations': [],
            'errors': []
        }
        
        parsed = urlparse(url)
        hostname = parsed.netloc
        
        # Check SSL Certificate
        if results['https_enabled']:
            try:
                context = ssl.create_default_context()
                with socket.create_connection((hostname, 443), timeout=10) as sock:
                    with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                        cert = ssock.getpeercert()
                        results['ssl_valid'] = True
                        results['ssl_expiry'] = cert.get('notAfter', 'Unknown')
                        results['ssl_issuer'] = dict(x[0] for x in cert.get('issuer', []))
            except ssl.SSLError as e:
                results['ssl_valid'] = False
                results['vulnerabilities'].append(f"SSL Error: {str(e)}")
            except Exception as e:
                results['errors'].append(f"SSL Check Error: {str(e)}")
        else:
            results['vulnerabilities'].append("Website does not use HTTPS")
            results['recommendations'].append("Enable HTTPS to encrypt data in transit")
        
        # Check Security Headers
        try:
            response = requests.get(url, timeout=10)
            headers = response.headers
            
            security_headers = {
                'Strict-Transport-Security': headers.get('Strict-Transport-Security'),
                'X-Content-Type-Options': headers.get('X-Content-Type-Options'),
                'X-Frame-Options': headers.get('X-Frame-Options'),
                'X-XSS-Protection': headers.get('X-XSS-Protection'),
                'Content-Security-Policy': headers.get('Content-Security-Policy'),
                'Referrer-Policy': headers.get('Referrer-Policy'),
                'Permissions-Policy': headers.get('Permissions-Policy')
            }
            
            results['security_headers'] = security_headers
            
            # Check for missing headers
            if not security_headers['Strict-Transport-Security'] and results['https_enabled']:
                results['vulnerabilities'].append("Missing HSTS header")
                results['recommendations'].append("Add Strict-Transport-Security header")
                
            if not security_headers['X-Content-Type-Options']:
                results['vulnerabilities'].append("Missing X-Content-Type-Options header")
                results['recommendations'].append("Add X-Content-Type-Options: nosniff")
                
            if not security_headers['X-Frame-Options']:
                results['vulnerabilities'].append("Missing X-Frame-Options header (Clickjacking risk)")
                results['recommendations'].append("Add X-Frame-Options: DENY or SAMEORIGIN")
                
            if not security_headers['Content-Security-Policy']:
                results['vulnerabilities'].append("Missing Content-Security-Policy header")
                results['recommendations'].append("Implement Content Security Policy")
                
        except Exception as e:
            results['errors'].append(f"Header Check Error: {str(e)}")
        
        return results
        
    except Exception as e:
        return {
            'url': url,
            'errors': [f"Security Check Error: {str(e)}"]
        }

def check_dns(url):
    """Check DNS information"""
    try:
        parsed = urlparse(url)
        hostname = parsed.netloc if parsed.netloc else url
        hostname = hostname.replace('www.', '')
        
        results = {
            'hostname': hostname,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'a_records': [],
            'aaaa_records': [],
            'mx_records': [],
            'ns_records': [],
            'txt_records': [],
            'cname_records': [],
            'errors': []
        }
        
        # A Records (IPv4)
        try:
            answers = dns.resolver.resolve(hostname, 'A')
            results['a_records'] = [str(rdata) for rdata in answers]
        except Exception as e:
            results['errors'].append(f"A Record Error: {str(e)}")
        
        # AAAA Records (IPv6)
        try:
            answers = dns.resolver.resolve(hostname, 'AAAA')
            results['aaaa_records'] = [str(rdata) for rdata in answers]
        except:
            pass  # IPv6 might not be configured
        
        # MX Records
        try:
            answers = dns.resolver.resolve(hostname, 'MX')
            results['mx_records'] = [f"{rdata.preference} {rdata.exchange}" for rdata in answers]
        except Exception as e:
            results['errors'].append(f"MX Record Error: {str(e)}")
        
        # NS Records
        try:
            answers = dns.resolver.resolve(hostname, 'NS')
            results['ns_records'] = [str(rdata) for rdata in answers]
        except Exception as e:
            results['errors'].append(f"NS Record Error: {str(e)}")
        
        # TXT Records
        try:
            answers = dns.resolver.resolve(hostname, 'TXT')
            results['txt_records'] = [str(rdata) for rdata in answers]
        except:
            pass  # TXT records might not exist
        
        return results
        
    except Exception as e:
        return {
            'hostname': hostname if 'hostname' in locals() else url,
            'errors': [f"DNS Check Error: {str(e)}"]
        }

def analyze_headers(url):
    """Analyze HTTP headers"""
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            
        results = {
            'url': url,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'request_headers': {},
            'response_headers': {},
            'cookies': [],
            'redirects': [],
            'errors': []
        }
        
        session = requests.Session()
        response = session.get(url, timeout=10, allow_redirects=True)
        
        # Response headers
        results['response_headers'] = dict(response.headers)
        
        # Cookies
        for cookie in session.cookies:
            results['cookies'].append({
                'name': cookie.name,
                'value': cookie.value[:20] + '...' if len(cookie.value) > 20 else cookie.value,
                'domain': cookie.domain,
                'path': cookie.path,
                'secure': cookie.secure,
                'httponly': cookie.has_nonstandard_attr('HttpOnly')
            })
        
        # Redirect history
        if response.history:
            for resp in response.history:
                results['redirects'].append({
                    'status': resp.status_code,
                    'url': resp.url,
                    'location': resp.headers.get('Location', 'N/A')
                })
        
        return results
        
    except Exception as e:
        return {
            'url': url,
            'errors': [f"Header Analysis Error: {str(e)}"]
        }

def check_endpoint_performance(url, method='GET', headers=None, body=None):
    """Check specific endpoint performance"""
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            
        results = {
            'url': url,
            'method': method,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'response_time': None,
            'status_code': None,
            'content_type': None,
            'content_length': None,
            'response_headers': {},
            'errors': []
        }
        
        start = time.time()
        
        if method.upper() == 'GET':
            response = requests.get(url, headers=headers, timeout=30)
        elif method.upper() == 'POST':
            response = requests.post(url, headers=headers, data=body, timeout=30)
        elif method.upper() == 'PUT':
            response = requests.put(url, headers=headers, data=body, timeout=30)
        elif method.upper() == 'DELETE':
            response = requests.delete(url, headers=headers, timeout=30)
        else:
            response = requests.request(method, url, headers=headers, data=body, timeout=30)
        
        response_time = round((time.time() - start) * 1000, 2)
        
        results['response_time'] = response_time
        results['status_code'] = response.status_code
        results['content_type'] = response.headers.get('Content-Type', 'Unknown')
        results['content_length'] = len(response.content)
        results['response_headers'] = dict(response.headers)
        
        return results
        
    except Exception as e:
        return {
            'url': url,
            'method': method,
            'errors': [f"Endpoint Check Error: {str(e)}"]
        }

# Routes
@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/performance', methods=['POST'])
def api_performance():
    """API endpoint for performance check"""
    data = request.get_json()
    url = data.get('url', '')
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    if not validators.url(url) and not validators.domain(url):
        return jsonify({'error': 'Invalid URL format'}), 400
    
    results = check_website_performance(url)
    return jsonify(results)

@app.route('/api/security', methods=['POST'])
def api_security():
    """API endpoint for security check"""
    data = request.get_json()
    url = data.get('url', '')
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    if not validators.url(url) and not validators.domain(url):
        return jsonify({'error': 'Invalid URL format'}), 400
    
    results = check_security(url)
    return jsonify(results)

@app.route('/api/dns', methods=['POST'])
def api_dns():
    """API endpoint for DNS check"""
    data = request.get_json()
    url = data.get('url', '')
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    results = check_dns(url)
    return jsonify(results)

@app.route('/api/headers', methods=['POST'])
def api_headers():
    """API endpoint for header analysis"""
    data = request.get_json()
    url = data.get('url', '')
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    if not validators.url(url) and not validators.domain(url):
        return jsonify({'error': 'Invalid URL format'}), 400
    
    results = analyze_headers(url)
    return jsonify(results)

@app.route('/api/endpoint', methods=['POST'])
def api_endpoint():
    """API endpoint for endpoint performance check"""
    data = request.get_json()
    url = data.get('url', '')
    method = data.get('method', 'GET')
    headers = data.get('headers', None)
    body = data.get('body', None)
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    if not validators.url(url) and not validators.domain(url):
        return jsonify({'error': 'Invalid URL format'}), 400
    
    results = check_endpoint_performance(url, method, headers, body)
    return jsonify(results)

@app.route('/api/full-scan', methods=['POST'])
def api_full_scan():
    """API endpoint for comprehensive scan"""
    data = request.get_json()
    url = data.get('url', '')
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    if not validators.url(url) and not validators.domain(url):
        return jsonify({'error': 'Invalid URL format'}), 400
    
    results = {
        'performance': check_website_performance(url),
        'security': check_security(url),
        'dns': check_dns(url),
        'headers': analyze_headers(url)
    }
    
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
