"""
Advanced Security Scanner Module
Comprehensive security testing including SSL, headers, cookies, and vulnerabilities
"""
import ssl
import socket
import re
from datetime import datetime
from urllib.parse import urlparse
import requests
from typing import Dict, List, Any


class SecurityScanner:
    """Comprehensive security vulnerability scanner"""
    
    def __init__(self, timeout=30):
        self.timeout = timeout
        self.vulnerabilities = []
        self.score = 0
        
    def scan(self, url: str, response: requests.Response = None) -> Dict[str, Any]:
        """Perform comprehensive security scan"""
        results = {
            'ssl': self._check_ssl(url),
            'headers': self._check_security_headers(response.headers if response else {}),
            'cookies': self._check_cookies(response.headers if response else {}),
            'vulnerabilities': [],
            'score': 0,
            'grade': 'F',
            'ssl_details': {},
            'header_analysis': {}
        }
        
        # Collect all vulnerabilities
        self.vulnerabilities = []
        self.score = 0
        
        # Check HTTPS
        self._check_https(url)
        
        # Check SSL/TLS
        ssl_results = self._check_ssl_advanced(url)
        results['ssl_details'] = ssl_results
        
        # Check security headers
        header_results = self._check_headers_advanced(response.headers if response else {})
        results['header_analysis'] = header_results
        
        # Check cookies
        if response:
            self._check_cookies_advanced(response)
        
        # Check for common vulnerabilities
        if response:
            self._check_common_vulnerabilities(response)
            self._check_information_disclosure(response.headers)
            self._check_cors_configuration(response.headers)
            self._check_content_security(response)
        
        # Calculate final score and grade
        results['vulnerabilities'] = self.vulnerabilities
        results['score'] = min(100, max(0, self.score))
        results['grade'] = self._calculate_grade(results['score'])
        
        return results
    
    def _check_https(self, url: str):
        """Check if site uses HTTPS"""
        if not url.startswith('https://'):
            self.vulnerabilities.append({
                'severity': 'critical',
                'category': 'Encryption',
                'issue': 'No HTTPS - Connection is not encrypted',
                'recommendation': 'Implement SSL/TLS certificate and force HTTPS redirect',
                'impact': 'All data transmitted between client and server can be intercepted and read',
                'cvss_score': 9.0,
                'cwe': 'CWE-319: Cleartext Transmission of Sensitive Information'
            })
        else:
            self.score += 20
    
    def _check_ssl(self, url: str) -> Dict[str, Any]:
        """Basic SSL check"""
        ssl_info = {
            'valid': False,
            'expires': None,
            'issuer': None,
            'version': None,
            'cipher': None
        }
        
        try:
            if url.startswith('https://'):
                parsed = urlparse(url)
                hostname = parsed.netloc.split(':')[0]
                
                context = ssl.create_default_context()
                with socket.create_connection((hostname, 443), timeout=self.timeout) as sock:
                    with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                        cert = ssock.getpeercert()
                        ssl_info['valid'] = True
                        ssl_info['expires'] = cert.get('notAfter')
                        ssl_info['version'] = ssock.version()
                        ssl_info['cipher'] = ssock.cipher()
                        
                        # Extract issuer
                        if 'issuer' in cert:
                            ssl_info['issuer'] = dict(x[0] for x in cert['issuer'])
        except Exception as e:
            ssl_info['error'] = str(e)
        
        return ssl_info
    
    def _check_ssl_advanced(self, url: str) -> Dict[str, Any]:
        """Advanced SSL/TLS security checks"""
        ssl_details = {
            'protocol_version': None,
            'cipher_suite': None,
            'key_size': None,
            'certificate_chain': [],
            'issues': []
        }
        
        try:
            if url.startswith('https://'):
                parsed = urlparse(url)
                hostname = parsed.netloc.split(':')[0]
                
                context = ssl.create_default_context()
                with socket.create_connection((hostname, 443), timeout=self.timeout) as sock:
                    with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                        ssl_version = ssock.version()
                        cipher = ssock.cipher()
                        
                        ssl_details['protocol_version'] = ssl_version
                        ssl_details['cipher_suite'] = cipher[0] if cipher else None
                        ssl_details['key_size'] = cipher[2] if cipher else None
                        
                        # Check SSL/TLS version
                        if ssl_version in ['TLSv1.3', 'TLSv1.2']:
                            self.score += 15
                        elif ssl_version == 'TLSv1.1':
                            self.vulnerabilities.append({
                                'severity': 'high',
                                'category': 'Encryption',
                                'issue': f'Outdated TLS version: {ssl_version}',
                                'recommendation': 'Upgrade to TLS 1.2 or TLS 1.3',
                                'impact': 'TLS 1.1 has known vulnerabilities and is deprecated',
                                'cvss_score': 7.5,
                                'cwe': 'CWE-327: Use of a Broken or Risky Cryptographic Algorithm'
                            })
                            self.score += 5
                        else:
                            self.vulnerabilities.append({
                                'severity': 'critical',
                                'category': 'Encryption',
                                'issue': f'Severely outdated TLS version: {ssl_version}',
                                'recommendation': 'Immediately upgrade to TLS 1.2 or TLS 1.3',
                                'impact': 'Vulnerable to known attacks like POODLE, BEAST, etc.',
                                'cvss_score': 9.0,
                                'cwe': 'CWE-327: Use of a Broken or Risky Cryptographic Algorithm'
                            })
                        
                        # Check cipher strength
                        if cipher and cipher[2]:
                            key_size = cipher[2]
                            if key_size < 128:
                                self.vulnerabilities.append({
                                    'severity': 'critical',
                                    'category': 'Encryption',
                                    'issue': f'Weak cipher key size: {key_size} bits',
                                    'recommendation': 'Use ciphers with at least 256-bit keys',
                                    'impact': 'Weak encryption can be broken with current computing power',
                                    'cvss_score': 8.0
                                })
                            elif key_size >= 256:
                                self.score += 5
                        
                        # Check certificate
                        cert = ssock.getpeercert()
                        if cert:
                            # Check expiration
                            not_after = cert.get('notAfter')
                            if not_after:
                                exp_date = datetime.strptime(not_after, '%b %d %H:%M:%S %Y %Z')
                                days_until_expiry = (exp_date - datetime.now()).days
                                
                                if days_until_expiry < 0:
                                    self.vulnerabilities.append({
                                        'severity': 'critical',
                                        'category': 'Certificate',
                                        'issue': 'SSL certificate has expired',
                                        'recommendation': 'Renew SSL certificate immediately',
                                        'impact': 'Browsers will show security warnings to users',
                                        'cvss_score': 9.0
                                    })
                                elif days_until_expiry < 30:
                                    self.vulnerabilities.append({
                                        'severity': 'medium',
                                        'category': 'Certificate',
                                        'issue': f'SSL certificate expires soon ({days_until_expiry} days)',
                                        'recommendation': 'Renew SSL certificate',
                                        'impact': 'Certificate will expire, causing security warnings',
                                        'cvss_score': 5.0
                                    })
        
        except Exception as e:
            ssl_details['error'] = str(e)
            self.vulnerabilities.append({
                'severity': 'high',
                'category': 'SSL/TLS',
                'issue': f'SSL/TLS connection error: {str(e)}',
                'recommendation': 'Check SSL/TLS configuration',
                'impact': 'Cannot establish secure connection',
                'cvss_score': 7.0
            })
        
        return ssl_details
    
    def _check_security_headers(self, headers: Dict) -> Dict[str, Any]:
        """Check for security headers"""
        security_headers = {
            'present': [],
            'missing': [],
            'score': 0
        }
        
        important_headers = {
            'Strict-Transport-Security': 20,
            'Content-Security-Policy': 20,
            'X-Frame-Options': 10,
            'X-Content-Type-Options': 10,
            'X-XSS-Protection': 5,
            'Referrer-Policy': 5,
            'Permissions-Policy': 10
        }
        
        for header, points in important_headers.items():
            if header in headers:
                security_headers['present'].append(header)
                security_headers['score'] += points
            else:
                security_headers['missing'].append(header)
        
        return security_headers
    
    def _check_headers_advanced(self, headers: Dict) -> Dict[str, Any]:
        """Advanced security header analysis"""
        header_analysis = {
            'security_headers': {},
            'issues': []
        }
        
        # Security header configurations
        security_configs = {
            'Strict-Transport-Security': {
                'points': 20,
                'severity': 'high',
                'description': 'Enforces HTTPS connections',
                'example': 'max-age=31536000; includeSubDomains; preload',
                'check_func': self._check_hsts
            },
            'Content-Security-Policy': {
                'points': 20,
                'severity': 'high',
                'description': 'Prevents XSS and injection attacks',
                'example': "default-src 'self'; script-src 'self' 'unsafe-inline'",
                'check_func': self._check_csp
            },
            'X-Frame-Options': {
                'points': 10,
                'severity': 'medium',
                'description': 'Prevents clickjacking attacks',
                'example': 'DENY or SAMEORIGIN',
                'check_func': self._check_frame_options
            },
            'X-Content-Type-Options': {
                'points': 10,
                'severity': 'medium',
                'description': 'Prevents MIME-sniffing',
                'example': 'nosniff',
                'check_func': None
            },
            'X-XSS-Protection': {
                'points': 5,
                'severity': 'low',
                'description': 'Legacy XSS protection (deprecated but still useful)',
                'example': '1; mode=block',
                'check_func': None
            },
            'Referrer-Policy': {
                'points': 5,
                'severity': 'low',
                'description': 'Controls referrer information leakage',
                'example': 'strict-origin-when-cross-origin',
                'check_func': None
            },
            'Permissions-Policy': {
                'points': 10,
                'severity': 'low',
                'description': 'Controls browser features and APIs',
                'example': 'geolocation=(), microphone=(), camera=()',
                'check_func': None
            }
        }
        
        for header_name, config in security_configs.items():
            if header_name in headers:
                self.score += config['points']
                header_analysis['security_headers'][header_name] = headers[header_name]
                
                # Run specific checks if available
                if config.get('check_func'):
                    config['check_func'](headers[header_name])
            else:
                self.vulnerabilities.append({
                    'severity': config['severity'],
                    'category': 'Security Headers',
                    'issue': f'Missing {header_name} header',
                    'recommendation': f"Add '{header_name}: {config['example']}'",
                    'impact': config['description'],
                    'cwe': 'CWE-693: Protection Mechanism Failure'
                })
        
        return header_analysis
    
    def _check_hsts(self, hsts_value: str):
        """Check HSTS header configuration"""
        if 'max-age' not in hsts_value.lower():
            self.vulnerabilities.append({
                'severity': 'medium',
                'category': 'HSTS Configuration',
                'issue': 'HSTS header missing max-age directive',
                'recommendation': 'Add max-age directive (recommended: 31536000 for 1 year)',
                'impact': 'HSTS will not be enforced properly'
            })
        
        if 'includesubdomains' not in hsts_value.lower():
            self.vulnerabilities.append({
                'severity': 'low',
                'category': 'HSTS Configuration',
                'issue': 'HSTS header missing includeSubDomains directive',
                'recommendation': 'Add includeSubDomains to protect all subdomains',
                'impact': 'Subdomains may not enforce HTTPS'
            })
    
    def _check_csp(self, csp_value: str):
        """Check Content Security Policy configuration"""
        if "'unsafe-inline'" in csp_value:
            self.vulnerabilities.append({
                'severity': 'medium',
                'category': 'CSP Configuration',
                'issue': "CSP contains 'unsafe-inline' directive",
                'recommendation': "Remove 'unsafe-inline' and use nonces or hashes",
                'impact': 'Reduces protection against XSS attacks',
                'cvss_score': 5.0
            })
        
        if "'unsafe-eval'" in csp_value:
            self.vulnerabilities.append({
                'severity': 'medium',
                'category': 'CSP Configuration',
                'issue': "CSP contains 'unsafe-eval' directive",
                'recommendation': "Remove 'unsafe-eval' directive",
                'impact': 'Allows dangerous eval() functions, increasing XSS risk',
                'cvss_score': 5.5
            })
    
    def _check_frame_options(self, frame_value: str):
        """Check X-Frame-Options configuration"""
        valid_values = ['DENY', 'SAMEORIGIN']
        if frame_value.upper() not in valid_values:
            self.vulnerabilities.append({
                'severity': 'low',
                'category': 'Frame Options',
                'issue': f'X-Frame-Options has invalid value: {frame_value}',
                'recommendation': 'Use DENY or SAMEORIGIN',
                'impact': 'May not properly prevent clickjacking'
            })
    
    def _check_cookies(self, headers: Dict) -> List[Dict]:
        """Check cookie security"""
        cookie_issues = []
        
        if 'Set-Cookie' in headers:
            cookies = headers['Set-Cookie']
            
            if 'Secure' not in cookies:
                cookie_issues.append('Secure flag')
            
            if 'HttpOnly' not in cookies:
                cookie_issues.append('HttpOnly flag')
            
            if 'SameSite' not in cookies:
                cookie_issues.append('SameSite attribute')
        
        return cookie_issues
    
    def _check_cookies_advanced(self, response: requests.Response):
        """Advanced cookie security analysis"""
        if not response.cookies:
            return
        
        for cookie in response.cookies:
            issues = []
            
            if not cookie.secure:
                issues.append('missing Secure flag')
            
            if not cookie.has_nonstandard_attr('HttpOnly'):
                issues.append('missing HttpOnly flag')
            
            if not cookie.has_nonstandard_attr('SameSite'):
                issues.append('missing SameSite attribute')
            
            if issues:
                self.vulnerabilities.append({
                    'severity': 'medium',
                    'category': 'Cookie Security',
                    'issue': f'Cookie "{cookie.name}" has security issues: {", ".join(issues)}',
                    'recommendation': 'Add Secure, HttpOnly, and SameSite attributes to all cookies',
                    'impact': 'Cookies vulnerable to interception and XSS attacks',
                    'cwe': 'CWE-614: Sensitive Cookie in HTTPS Session Without Secure Attribute'
                })
    
    def _check_information_disclosure(self, headers: Dict):
        """Check for information disclosure in headers"""
        disclosure_headers = {
            'Server': 'server software and version',
            'X-Powered-By': 'technology stack',
            'X-AspNet-Version': 'ASP.NET version',
            'X-AspNetMvc-Version': 'ASP.NET MVC version',
            'X-Generator': 'CMS or framework'
        }
        
        for header, info_type in disclosure_headers.items():
            if header in headers:
                self.vulnerabilities.append({
                    'severity': 'low',
                    'category': 'Information Disclosure',
                    'issue': f'{header} header reveals {info_type}: {headers[header]}',
                    'recommendation': f'Remove or obfuscate {header} header',
                    'impact': 'Attackers can identify server software and target specific vulnerabilities',
                    'cwe': 'CWE-200: Exposure of Sensitive Information to an Unauthorized Actor'
                })
    
    def _check_cors_configuration(self, headers: Dict):
        """Check CORS configuration"""
        if 'Access-Control-Allow-Origin' in headers:
            origin = headers['Access-Control-Allow-Origin']
            
            if origin == '*':
                self.vulnerabilities.append({
                    'severity': 'medium',
                    'category': 'CORS Configuration',
                    'issue': 'CORS allows all origins (Access-Control-Allow-Origin: *)',
                    'recommendation': 'Restrict CORS to specific trusted domains',
                    'impact': 'Any website can make requests to your API',
                    'cvss_score': 5.0,
                    'cwe': 'CWE-942: Overly Permissive Cross-domain Whitelist'
                })
            
            if 'Access-Control-Allow-Credentials' in headers and origin == '*':
                self.vulnerabilities.append({
                    'severity': 'high',
                    'category': 'CORS Configuration',
                    'issue': 'CORS allows credentials from any origin',
                    'recommendation': 'Never use Access-Control-Allow-Credentials with wildcard origin',
                    'impact': 'Severe security risk - credentials can be stolen',
                    'cvss_score': 7.5,
                    'cwe': 'CWE-942: Overly Permissive Cross-domain Whitelist'
                })
    
    def _check_content_security(self, response: requests.Response):
        """Check content-related security"""
        content_type = response.headers.get('Content-Type', '')
        
        # Check for missing charset
        if 'text/html' in content_type and 'charset' not in content_type.lower():
            self.vulnerabilities.append({
                'severity': 'low',
                'category': 'Content Security',
                'issue': 'Missing charset in Content-Type header',
                'recommendation': 'Add charset=utf-8 to Content-Type header',
                'impact': 'May lead to encoding-based XSS attacks'
            })
    
    def _check_common_vulnerabilities(self, response: requests.Response):
        """Check for common web vulnerabilities"""
        content = response.text.lower() if hasattr(response, 'text') else ''
        
        # Check for SQL error messages
        sql_errors = [
            'sql syntax', 'mysql error', 'ora-', 'postgresql error',
            'sqlite error', 'microsoft ole db'
        ]
        
        for error in sql_errors:
            if error in content:
                self.vulnerabilities.append({
                    'severity': 'high',
                    'category': 'Information Disclosure',
                    'issue': 'SQL error messages visible in response',
                    'recommendation': 'Disable detailed error messages in production',
                    'impact': 'Reveals database structure and may indicate SQL injection vulnerability',
                    'cvss_score': 7.0,
                    'cwe': 'CWE-209: Generation of Error Message Containing Sensitive Information'
                })
                break
        
        # Check for stack traces
        stack_traces = ['traceback', 'stack trace', 'at line', 'exception']
        
        found_trace = False
        for trace in stack_traces:
            if trace in content and not found_trace:
                self.vulnerabilities.append({
                    'severity': 'medium',
                    'category': 'Information Disclosure',
                    'issue': 'Stack trace or detailed error visible in response',
                    'recommendation': 'Implement custom error pages and disable debug mode',
                    'impact': 'Reveals application structure and code paths',
                    'cwe': 'CWE-209: Generation of Error Message Containing Sensitive Information'
                })
                found_trace = True
                break
    
    def _calculate_grade(self, score: int) -> str:
        """Calculate letter grade from score"""
        if score >= 95:
            return 'A+'
        elif score >= 85:
            return 'A'
        elif score >= 70:
            return 'B'
        elif score >= 60:
            return 'C'
        elif score >= 50:
            return 'D'
        else:
            return 'F'
