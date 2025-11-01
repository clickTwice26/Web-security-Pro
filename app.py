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

def identify_dns_provider(nameservers):
    """Identify DNS provider from nameservers"""
    if not nameservers:
        return 'Unknown'
    
    ns_string = ' '.join([str(ns) for ns in nameservers]).lower()
    
    providers = {
        'Cloudflare': ['cloudflare.com', 'ns.cloudflare.com'],
        'Route 53 (AWS)': ['awsdns', 'amazonaws.com'],
        'Google Cloud DNS': ['googledomains.com', 'google.com', 'ns-cloud'],
        'Azure DNS': ['azure-dns.com', 'microsoft.com'],
        'GoDaddy': ['domaincontrol.com', 'godaddy.com'],
        'Namecheap': ['namecheaphosting.com', 'registrar-servers.com'],
        'DigitalOcean': ['digitalocean.com', 'ns.digitalocean.com'],
        'Cloudns': ['cloudns.net'],
        'DNS Made Easy': ['dnsmadeeasy.com'],
        'Dyn': ['dynect.net'],
        'NS1': ['nsone.net'],
        'Akamai': ['akam.net', 'akamai.net'],
        'Linode': ['linode.com'],
        'Vultr': ['vultr.com'],
        'Hetzner': ['hetzner.com'],
        'OVH': ['ovh.net'],
        'Bluehost': ['bluehost.com'],
        'HostGator': ['hostgator.com'],
        'DreamHost': ['dreamhost.com'],
        'Squarespace': ['squarespace.com']
    }
    
    for provider, keywords in providers.items():
        for keyword in keywords:
            if keyword in ns_string:
                return provider
    
    # Return first nameserver if no match
    return f'Custom ({str(nameservers[0])[:50]}...)'

def get_dns_info(domain):
    """Get comprehensive DNS information including provider"""
    dns_info = {
        'a_records': [],
        'aaaa_records': [],
        'mx_records': [],
        'ns_records': [],
        'txt_records': [],
        'cname_records': [],
        'soa_record': None,
        'dns_provider': 'Unknown'
    }
    
    try:
        # A Records (IPv4)
        try:
            answers = dns.resolver.resolve(domain, 'A')
            dns_info['a_records'] = [str(rdata) for rdata in answers]
        except:
            pass
        
        # AAAA Records (IPv6)
        try:
            answers = dns.resolver.resolve(domain, 'AAAA')
            dns_info['aaaa_records'] = [str(rdata) for rdata in answers]
        except:
            pass
        
        # MX Records
        try:
            answers = dns.resolver.resolve(domain, 'MX')
            dns_info['mx_records'] = [f"{rdata.preference} {str(rdata.exchange)}" for rdata in answers]
        except:
            pass
        
        # NS Records (Name Servers)
        try:
            answers = dns.resolver.resolve(domain, 'NS')
            ns_list = [str(rdata).rstrip('.') for rdata in answers]
            dns_info['ns_records'] = ns_list
            dns_info['dns_provider'] = identify_dns_provider(ns_list)
        except:
            pass
        
        # TXT Records
        try:
            answers = dns.resolver.resolve(domain, 'TXT')
            dns_info['txt_records'] = [str(rdata).replace('"', '') for rdata in answers]
        except:
            pass
        
        # SOA Record
        try:
            answers = dns.resolver.resolve(domain, 'SOA')
            soa = answers[0]
            dns_info['soa_record'] = {
                'mname': str(soa.mname),
                'rname': str(soa.rname),
                'serial': soa.serial,
                'refresh': soa.refresh,
                'retry': soa.retry,
                'expire': soa.expire,
                'minimum': soa.minimum
            }
        except:
            pass
        
    except Exception as e:
        dns_info['error'] = str(e)
    
    return dns_info

def check_security_vulnerabilities(url, response, headers):
    """Check for security vulnerabilities"""
    vulnerabilities = []
    recommendations = []
    score = 0
    
    # Check HTTPS
    if not url.startswith('https://'):
        vulnerabilities.append({
            'severity': 'critical',
            'category': 'Encryption',
            'issue': 'No HTTPS - Connection is not encrypted',
            'recommendation': 'Implement SSL/TLS certificate and force HTTPS redirect',
            'impact': 'Data transmitted between client and server can be intercepted'
        })
    else:
        score += 20
        
        # Check SSL/TLS version
        try:
            parsed = urlparse(url)
            hostname = parsed.netloc
            context = ssl.create_default_context()
            with socket.create_connection((hostname, 443), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    ssl_version = ssock.version()
                    if ssl_version in ['TLSv1.2', 'TLSv1.3']:
                        score += 10
                    else:
                        vulnerabilities.append({
                            'severity': 'high',
                            'category': 'Encryption',
                            'issue': f'Outdated SSL/TLS version: {ssl_version}',
                            'recommendation': 'Upgrade to TLS 1.2 or TLS 1.3',
                            'impact': 'Older TLS versions have known vulnerabilities'
                        })
        except:
            pass
    
    # Security Headers Check
    security_headers = {
        'Strict-Transport-Security': {
            'points': 20,
            'severity': 'high',
            'description': 'Forces browsers to use HTTPS',
            'example': 'max-age=31536000; includeSubDomains'
        },
        'Content-Security-Policy': {
            'points': 20,
            'severity': 'high',
            'description': 'Prevents XSS and injection attacks',
            'example': "default-src 'self'"
        },
        'X-Frame-Options': {
            'points': 10,
            'severity': 'medium',
            'description': 'Prevents clickjacking attacks',
            'example': 'DENY or SAMEORIGIN'
        },
        'X-Content-Type-Options': {
            'points': 10,
            'severity': 'medium',
            'description': 'Prevents MIME-sniffing',
            'example': 'nosniff'
        },
        'X-XSS-Protection': {
            'points': 5,
            'severity': 'low',
            'description': 'Legacy XSS protection',
            'example': '1; mode=block'
        },
        'Referrer-Policy': {
            'points': 5,
            'severity': 'low',
            'description': 'Controls referrer information',
            'example': 'strict-origin-when-cross-origin'
        },
        'Permissions-Policy': {
            'points': 10,
            'severity': 'low',
            'description': 'Controls browser features',
            'example': 'geolocation=(self)'
        }
    }
    
    for header, config in security_headers.items():
        if header in headers:
            score += config['points']
        else:
            vulnerabilities.append({
                'severity': config['severity'],
                'category': 'Security Headers',
                'issue': f'Missing {header} header',
                'recommendation': f"Add '{header}: {config['example']}'",
                'impact': config['description']
            })
    
    # Check for information disclosure
    disclosure_headers = ['Server', 'X-Powered-By', 'X-AspNet-Version', 'X-AspNetMvc-Version']
    for header in disclosure_headers:
        if header in headers:
            vulnerabilities.append({
                'severity': 'low',
                'category': 'Information Disclosure',
                'issue': f'{header} header reveals server details: {headers[header]}',
                'recommendation': f'Remove or obfuscate {header} header',
                'impact': 'Attackers can identify server software and target specific vulnerabilities'
            })
    
    # Check cookies
    if 'Set-Cookie' in headers:
        cookies = headers['Set-Cookie']
        cookie_issues = []
        
        if 'Secure' not in cookies:
            cookie_issues.append('Secure flag')
        if 'HttpOnly' not in cookies:
            cookie_issues.append('HttpOnly flag')
        if 'SameSite' not in cookies:
            cookie_issues.append('SameSite attribute')
        
        if cookie_issues:
            vulnerabilities.append({
                'severity': 'medium',
                'category': 'Cookie Security',
                'issue': f'Cookies missing: {", ".join(cookie_issues)}',
                'recommendation': 'Add Secure, HttpOnly, and SameSite attributes to all cookies',
                'impact': 'Cookies vulnerable to interception and XSS attacks'
            })
    
    # Check for clickjacking protection
    if 'X-Frame-Options' not in headers and 'Content-Security-Policy' not in headers:
        vulnerabilities.append({
            'severity': 'medium',
            'category': 'Clickjacking',
            'issue': 'No frame protection detected',
            'recommendation': "Add X-Frame-Options: DENY or CSP frame-ancestors directive",
            'impact': 'Website can be embedded in iframes for clickjacking attacks'
        })
    
    # Performance-based recommendations
    if response:
        content_size = len(response.content)
        
        if content_size > 1024 * 1024:  # 1MB
            recommendations.append({
                'type': 'performance',
                'severity': 'medium',
                'category': 'Page Size',
                'issue': f'Large page size: {content_size / 1024 / 1024:.2f} MB',
                'suggestion': 'Enable compression, optimize images, and minify resources'
            })
        
        # Check for compression
        if 'Content-Encoding' not in headers:
            recommendations.append({
                'type': 'performance',
                'severity': 'medium',
                'category': 'Compression',
                'issue': 'No content compression detected',
                'suggestion': 'Enable gzip or brotli compression on server'
            })
        
        # Check caching
        if 'Cache-Control' not in headers:
            recommendations.append({
                'type': 'performance',
                'severity': 'low',
                'category': 'Caching',
                'issue': 'No cache control headers',
                'suggestion': 'Implement proper caching headers for static resources'
            })
    
    # Calculate grade
    if score >= 90:
        grade = 'A+'
    elif score >= 80:
        grade = 'A'
    elif score >= 70:
        grade = 'B'
    elif score >= 60:
        grade = 'C'
    elif score >= 50:
        grade = 'D'
    else:
        grade = 'F'
    
    return {
        'vulnerabilities': vulnerabilities,
        'recommendations': recommendations,
        'score': score,
        'grade': grade
    }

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
            'content_size_readable': None,
            'redirect_count': 0,
            'resources': {
                'scripts': 0,
                'stylesheets': 0,
                'images': 0,
                'fonts': 0,
                'iframes': 0
            },
            'headers': {},
            'dns_info': {},
            'security': {},
            'errors': []
        }
        
        start_total = time.time()
        
        # DNS Lookup
        try:
            dns_start = time.time()
            parsed = urlparse(url)
            domain = parsed.netloc
            socket.gethostbyname(domain)
            results['dns_lookup'] = round((time.time() - dns_start) * 1000, 2)
            
            # Get DNS information
            results['dns_info'] = get_dns_info(domain)
        except Exception as e:
            results['errors'].append(f"DNS Lookup Error: {str(e)}")
        
        # HTTP Request with timing
        try:
            req_start = time.time()
            response = requests.get(url, timeout=30, allow_redirects=True)
            results['response_time'] = round((time.time() - req_start) * 1000, 2)
            results['status_code'] = response.status_code
            results['content_size'] = len(response.content)
            results['content_size_readable'] = format_bytes(len(response.content))
            results['redirect_count'] = len(response.history)
            results['headers'] = dict(response.headers)
            
            # Parse HTML for resources
            if 'text/html' in response.headers.get('Content-Type', ''):
                soup = BeautifulSoup(response.content, 'html.parser')
                results['resources']['scripts'] = len(soup.find_all('script'))
                results['resources']['stylesheets'] = len(soup.find_all('link', rel='stylesheet'))
                results['resources']['images'] = len(soup.find_all('img'))
                results['resources']['fonts'] = len(soup.find_all('link', rel='preload', as_='font'))
                results['resources']['iframes'] = len(soup.find_all('iframe'))
            
            # Security analysis with vulnerability checking
            security_analysis = check_security_vulnerabilities(url, response, results['headers'])
            results['security'] = security_analysis
            
        except Exception as e:
            results['errors'].append(f"HTTP Request Error: {str(e)}")
        
        results['total_time'] = round((time.time() - start_total) * 1000, 2)
        
        # Calculate performance score
        results['performance_score'] = calculate_performance_score(results)
        
        return results
    
    except Exception as e:
        return {'error': str(e)}

def format_bytes(bytes_num):
    """Format bytes to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_num < 1024.0:
            return f"{bytes_num:.2f} {unit}"
        bytes_num /= 1024.0
    return f"{bytes_num:.2f} TB"

def calculate_performance_score(results):
    """Calculate overall performance score"""
    score = 100
    
    # Response time penalty
    response_time = results.get('response_time', 0)
    if response_time > 3000:
        score -= 30
    elif response_time > 2000:
        score -= 20
    elif response_time > 1000:
        score -= 10
    
    # Size penalty
    size = results.get('content_size', 0)
    if size > 2 * 1024 * 1024:  # 2MB
        score -= 20
    elif size > 1 * 1024 * 1024:  # 1MB
        score -= 10
    
    # Redirect penalty
    if results.get('redirect_count', 0) > 2:
        score -= 10
    
    # Resource count penalty
    resources = results.get('resources', {})
    total_resources = sum(resources.values())
    if total_resources > 100:
        score -= 15
    elif total_resources > 50:
        score -= 10
    
    return max(0, score)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    url = data.get('url', '')
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    # Validate URL
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    if not validators.url(url):
        return jsonify({'error': 'Invalid URL format'}), 400
    
    results = check_website_performance(url)
    
    if 'error' in results:
        return jsonify(results), 400
    
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
