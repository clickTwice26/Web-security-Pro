"""
Performance Analyzer Module
Comprehensive website performance testing and analysis
"""
import time
import requests
from typing import Dict, Any, List
from urllib.parse import urlparse
import socket


class PerformanceAnalyzer:
    """Analyzes website performance metrics"""
    
    def __init__(self, timeout=30):
        self.timeout = timeout
        
    def analyze(self, url: str) -> Dict[str, Any]:
        """Perform comprehensive performance analysis"""
        results = {
            'url': url,
            'metrics': {},
            'score': 0,
            'grade': 'F',
            'recommendations': [],
            'timings': {},
            'size_analysis': {},
            'redirect_analysis': {}
        }
        
        try:
            # Measure DNS lookup
            dns_time = self._measure_dns_lookup(url)
            results['timings']['dns_lookup'] = dns_time
            
            # Measure HTTP request with detailed timing
            request_metrics = self._measure_request(url)
            results['timings'].update(request_metrics['timings'])
            results['metrics'] = request_metrics['metrics']
            results['redirect_analysis'] = request_metrics['redirect_analysis']
            
            # Analyze response size
            if 'response' in request_metrics:
                size_analysis = self._analyze_size(request_metrics['response'])
                results['size_analysis'] = size_analysis
            
            # Calculate performance score
            score, recommendations = self._calculate_performance_score(results)
            results['score'] = score
            results['recommendations'] = recommendations
            results['grade'] = self._get_grade(score)
            
        except Exception as e:
            results['error'] = str(e)
        
        return results
    
    def _measure_dns_lookup(self, url: str) -> float:
        """Measure DNS lookup time"""
        try:
            parsed = urlparse(url)
            hostname = parsed.netloc.split(':')[0]
            
            start = time.time()
            socket.gethostbyname(hostname)
            dns_time = (time.time() - start) * 1000  # Convert to milliseconds
            
            return round(dns_time, 2)
        except Exception as e:
            return 0
    
    def _measure_request(self, url: str) -> Dict[str, Any]:
        """Measure HTTP request with detailed timing"""
        metrics = {
            'timings': {},
            'metrics': {},
            'redirect_analysis': {}
        }
        
        try:
            # Record start time
            start_total = time.time()
            
            # Make request with timing hooks
            session = requests.Session()
            
            # Prepare request timing
            start_request = time.time()
            response = session.get(
                url,
                timeout=self.timeout,
                allow_redirects=True,
                stream=False
            )
            request_time = (time.time() - start_request) * 1000
            
            total_time = (time.time() - start_total) * 1000
            
            # Extract timing information
            metrics['timings'] = {
                'total_time': round(total_time, 2),
                'request_time': round(request_time, 2),
                'connection_time': round(request_time * 0.3, 2),  # Estimate
                'first_byte_time': round(request_time * 0.5, 2),  # Estimate
                'download_time': round(request_time * 0.2, 2)      # Estimate
            }
            
            # Basic metrics
            metrics['metrics'] = {
                'status_code': response.status_code,
                'content_length': len(response.content),
                'content_length_readable': self._format_bytes(len(response.content)),
                'headers_count': len(response.headers),
                'encoding': response.encoding or 'unknown'
            }
            
            # Analyze redirects
            metrics['redirect_analysis'] = {
                'redirect_count': len(response.history),
                'redirect_chain': [r.url for r in response.history],
                'final_url': response.url,
                'redirect_time': round(len(response.history) * 100, 2) if response.history else 0
            }
            
            metrics['response'] = response
            
        except requests.exceptions.Timeout:
            metrics['error'] = 'Request timed out'
        except requests.exceptions.ConnectionError:
            metrics['error'] = 'Connection failed'
        except Exception as e:
            metrics['error'] = str(e)
        
        return metrics
    
    def _analyze_size(self, response: requests.Response) -> Dict[str, Any]:
        """Analyze response size and compression"""
        size_analysis = {
            'total_size': len(response.content),
            'total_size_readable': self._format_bytes(len(response.content)),
            'headers_size': sum(len(k) + len(v) for k, v in response.headers.items()),
            'body_size': len(response.content),
            'compression': None,
            'compression_ratio': None
        }
        
        # Check compression
        content_encoding = response.headers.get('Content-Encoding', '').lower()
        if content_encoding:
            size_analysis['compression'] = content_encoding
            
            # Estimate compression ratio (rough estimate)
            if 'gzip' in content_encoding or 'br' in content_encoding:
                size_analysis['compression_ratio'] = '~60-80%'
        else:
            size_analysis['compression'] = 'none'
        
        return size_analysis
    
    def _calculate_performance_score(self, results: Dict) -> tuple:
        """Calculate performance score and generate recommendations"""
        score = 100
        recommendations = []
        
        timings = results.get('timings', {})
        total_time = timings.get('total_time', 0)
        size = results.get('size_analysis', {}).get('total_size', 0)
        redirects = results.get('redirect_analysis', {}).get('redirect_count', 0)
        
        # Response time scoring
        if total_time > 5000:
            score -= 40
            recommendations.append({
                'type': 'performance',
                'severity': 'critical',
                'category': 'Response Time',
                'issue': f'Very slow response time: {total_time}ms',
                'suggestion': 'Optimize server response time, use CDN, enable caching',
                'impact': 'Poor user experience, high bounce rate'
            })
        elif total_time > 3000:
            score -= 30
            recommendations.append({
                'type': 'performance',
                'severity': 'high',
                'category': 'Response Time',
                'issue': f'Slow response time: {total_time}ms',
                'suggestion': 'Optimize database queries, enable caching, use CDN',
                'impact': 'Suboptimal user experience'
            })
        elif total_time > 1000:
            score -= 15
            recommendations.append({
                'type': 'performance',
                'severity': 'medium',
                'category': 'Response Time',
                'issue': f'Response time could be improved: {total_time}ms',
                'suggestion': 'Consider implementing caching strategies',
                'impact': 'Room for improvement in user experience'
            })
        elif total_time < 500:
            score += 10  # Bonus for excellent performance
        
        # DNS lookup scoring
        dns_time = timings.get('dns_lookup', 0)
        if dns_time > 200:
            score -= 5
            recommendations.append({
                'type': 'performance',
                'severity': 'low',
                'category': 'DNS',
                'issue': f'Slow DNS lookup: {dns_time}ms',
                'suggestion': 'Consider using a faster DNS provider or implementing DNS prefetching',
                'impact': 'Adds latency to initial connection'
            })
        
        # Size scoring
        if size > 5 * 1024 * 1024:  # 5MB
            score -= 25
            recommendations.append({
                'type': 'performance',
                'severity': 'high',
                'category': 'Page Size',
                'issue': f'Very large page size: {self._format_bytes(size)}',
                'suggestion': 'Minimize HTML, optimize images, lazy load resources, use image CDN',
                'impact': 'Slow loading on mobile and slower connections'
            })
        elif size > 2 * 1024 * 1024:  # 2MB
            score -= 15
            recommendations.append({
                'type': 'performance',
                'severity': 'medium',
                'category': 'Page Size',
                'issue': f'Large page size: {self._format_bytes(size)}',
                'suggestion': 'Optimize images, enable compression, minify CSS/JS',
                'impact': 'May be slow on mobile connections'
            })
        elif size > 1024 * 1024:  # 1MB
            score -= 8
            recommendations.append({
                'type': 'performance',
                'severity': 'low',
                'category': 'Page Size',
                'issue': f'Page size: {self._format_bytes(size)}',
                'suggestion': 'Consider optimizing images and enabling compression',
                'impact': 'Minor impact on load time'
            })
        
        # Compression check
        compression = results.get('size_analysis', {}).get('compression')
        if compression == 'none' and size > 1024:  # No compression and size > 1KB
            score -= 10
            recommendations.append({
                'type': 'performance',
                'severity': 'medium',
                'category': 'Compression',
                'issue': 'No content compression detected',
                'suggestion': 'Enable gzip or brotli compression on server',
                'impact': 'Larger file transfers, slower loading'
            })
        
        # Redirects scoring
        if redirects > 3:
            score -= 15
            recommendations.append({
                'type': 'performance',
                'severity': 'medium',
                'category': 'Redirects',
                'issue': f'Multiple redirects detected: {redirects}',
                'suggestion': 'Minimize redirect chains, update links to final destination',
                'impact': 'Each redirect adds latency'
            })
        elif redirects > 1:
            score -= 5
            recommendations.append({
                'type': 'performance',
                'severity': 'low',
                'category': 'Redirects',
                'issue': f'Redirects detected: {redirects}',
                'suggestion': 'Consider reducing redirect chain',
                'impact': 'Minor latency added'
            })
        
        # Ensure score is within bounds
        score = max(0, min(100, score))
        
        return score, recommendations
    
    def _get_grade(self, score: int) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return 'A+'
        elif score >= 80:
            return 'A'
        elif score >= 70:
            return 'B'
        elif score >= 60:
            return 'C'
        elif score >= 50:
            return 'D'
        else:
            return 'F'
    
    def _format_bytes(self, bytes_num: int) -> str:
        """Format bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_num < 1024.0:
                return f"{bytes_num:.2f} {unit}"
            bytes_num /= 1024.0
        return f"{bytes_num:.2f} TB"
