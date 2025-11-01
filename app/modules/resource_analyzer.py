"""
Resource Analyzer Module
Analyzes webpage resources (scripts, styles, images, etc.)
"""
from bs4 import BeautifulSoup
from typing import Dict, List, Any
from urllib.parse import urljoin, urlparse
import requests


class ResourceAnalyzer:
    """Analyzes webpage resources and dependencies"""
    
    def __init__(self):
        pass
    
    def analyze(self, response: requests.Response, base_url: str) -> Dict[str, Any]:
        """Analyze all resources in the webpage"""
        results = {
            'summary': {
                'scripts': 0,
                'stylesheets': 0,
                'images': 0,
                'fonts': 0,
                'iframes': 0,
                'external_resources': 0,
                'inline_resources': 0
            },
            'details': {
                'scripts': [],
                'stylesheets': [],
                'images': [],
                'fonts': [],
                'iframes': []
            },
            'analysis': {
                'external_domains': set(),
                'resource_types': {},
                'largest_resources': []
            },
            'recommendations': []
        }
        
        try:
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Analyze scripts
            self._analyze_scripts(soup, base_url, results)
            
            # Analyze stylesheets
            self._analyze_stylesheets(soup, base_url, results)
            
            # Analyze images
            self._analyze_images(soup, base_url, results)
            
            # Analyze fonts
            self._analyze_fonts(soup, base_url, results)
            
            # Analyze iframes
            self._analyze_iframes(soup, base_url, results)
            
            # Generate recommendations
            self._generate_recommendations(results)
            
            # Convert sets to lists for JSON serialization
            results['analysis']['external_domains'] = list(results['analysis']['external_domains'])
            
        except Exception as e:
            results['error'] = str(e)
        
        return results
    
    def _analyze_scripts(self, soup: BeautifulSoup, base_url: str, results: Dict):
        """Analyze JavaScript resources"""
        scripts = soup.find_all('script')
        results['summary']['scripts'] = len(scripts)
        
        for script in scripts:
            src = script.get('src')
            if src:
                # External script
                full_url = urljoin(base_url, src)
                results['summary']['external_resources'] += 1
                results['details']['scripts'].append({
                    'type': 'external',
                    'src': full_url,
                    'async': script.has_attr('async'),
                    'defer': script.has_attr('defer')
                })
                
                # Track external domain
                domain = urlparse(full_url).netloc
                if domain != urlparse(base_url).netloc:
                    results['analysis']['external_domains'].add(domain)
            else:
                # Inline script
                results['summary']['inline_resources'] += 1
                size = len(script.string) if script.string else 0
                results['details']['scripts'].append({
                    'type': 'inline',
                    'size': size
                })
    
    def _analyze_stylesheets(self, soup: BeautifulSoup, base_url: str, results: Dict):
        """Analyze CSS resources"""
        # External stylesheets
        links = soup.find_all('link', rel='stylesheet')
        
        # Inline styles
        styles = soup.find_all('style')
        
        results['summary']['stylesheets'] = len(links) + len(styles)
        
        for link in links:
            href = link.get('href')
            if href:
                full_url = urljoin(base_url, href)
                results['summary']['external_resources'] += 1
                results['details']['stylesheets'].append({
                    'type': 'external',
                    'href': full_url,
                    'media': link.get('media', 'all')
                })
                
                # Track external domain
                domain = urlparse(full_url).netloc
                if domain != urlparse(base_url).netloc:
                    results['analysis']['external_domains'].add(domain)
        
        for style in styles:
            size = len(style.string) if style.string else 0
            results['summary']['inline_resources'] += 1
            results['details']['stylesheets'].append({
                'type': 'inline',
                'size': size
            })
    
    def _analyze_images(self, soup: BeautifulSoup, base_url: str, results: Dict):
        """Analyze image resources"""
        images = soup.find_all('img')
        results['summary']['images'] = len(images)
        
        for img in images:
            src = img.get('src')
            if src:
                full_url = urljoin(base_url, src)
                results['details']['images'].append({
                    'src': full_url,
                    'alt': img.get('alt', ''),
                    'loading': img.get('loading', 'eager'),
                    'width': img.get('width'),
                    'height': img.get('height')
                })
                
                # Track external domain
                domain = urlparse(full_url).netloc
                if domain != urlparse(base_url).netloc:
                    results['analysis']['external_domains'].add(domain)
    
    def _analyze_fonts(self, soup: BeautifulSoup, base_url: str, results: Dict):
        """Analyze web font resources"""
        font_links = soup.find_all('link', rel='preload', as_='font')
        results['summary']['fonts'] = len(font_links)
        
        for font in font_links:
            href = font.get('href')
            if href:
                full_url = urljoin(base_url, href)
                results['details']['fonts'].append({
                    'href': full_url,
                    'type': font.get('type', 'unknown')
                })
    
    def _analyze_iframes(self, soup: BeautifulSoup, base_url: str, results: Dict):
        """Analyze iframe elements"""
        iframes = soup.find_all('iframe')
        results['summary']['iframes'] = len(iframes)
        
        for iframe in iframes:
            src = iframe.get('src')
            if src:
                full_url = urljoin(base_url, src)
                results['details']['iframes'].append({
                    'src': full_url,
                    'sandbox': iframe.get('sandbox', ''),
                    'loading': iframe.get('loading', 'eager')
                })
                
                # Track external domain
                domain = urlparse(full_url).netloc
                if domain != urlparse(base_url).netloc:
                    results['analysis']['external_domains'].add(domain)
    
    def _generate_recommendations(self, results: Dict):
        """Generate resource optimization recommendations"""
        summary = results['summary']
        recommendations = results['recommendations']
        
        # Too many scripts
        if summary['scripts'] > 15:
            recommendations.append({
                'type': 'performance',
                'severity': 'medium',
                'category': 'Scripts',
                'issue': f'Large number of scripts: {summary["scripts"]}',
                'suggestion': 'Bundle and minify JavaScript files, consider code splitting',
                'impact': 'Increases page load time and parsing overhead'
            })
        
        # Too many stylesheets
        if summary['stylesheets'] > 10:
            recommendations.append({
                'type': 'performance',
                'severity': 'medium',
                'category': 'Stylesheets',
                'issue': f'Large number of stylesheets: {summary["stylesheets"]}',
                'suggestion': 'Combine and minify CSS files',
                'impact': 'Multiple HTTP requests slow down page load'
            })
        
        # Too many images
        if summary['images'] > 50:
            recommendations.append({
                'type': 'performance',
                'severity': 'low',
                'category': 'Images',
                'issue': f'Large number of images: {summary["images"]}',
                'suggestion': 'Implement lazy loading, use image sprites or CSS for simple graphics',
                'impact': 'High bandwidth usage, slow page load'
            })
        
        # Check for lazy loading
        lazy_loaded = sum(1 for img in results['details']['images'] if img.get('loading') == 'lazy')
        if summary['images'] > 10 and lazy_loaded == 0:
            recommendations.append({
                'type': 'performance',
                'severity': 'medium',
                'category': 'Images',
                'issue': 'No lazy loading detected for images',
                'suggestion': 'Add loading="lazy" attribute to below-fold images',
                'impact': 'All images load immediately, slowing initial page load'
            })
        
        # Check for async/defer scripts
        external_scripts = [s for s in results['details']['scripts'] if s['type'] == 'external']
        non_async_scripts = [s for s in external_scripts if not s.get('async') and not s.get('defer')]
        
        if len(non_async_scripts) > 3:
            recommendations.append({
                'type': 'performance',
                'severity': 'medium',
                'category': 'Scripts',
                'issue': f'{len(non_async_scripts)} scripts without async/defer attributes',
                'suggestion': 'Add async or defer attributes to non-critical scripts',
                'impact': 'Scripts block HTML parsing, delaying page render'
            })
        
        # Too many external domains
        external_domains = len(results['analysis']['external_domains'])
        if external_domains > 5:
            recommendations.append({
                'type': 'performance',
                'severity': 'low',
                'category': 'External Resources',
                'issue': f'Resources loaded from {external_domains} external domains',
                'suggestion': 'Minimize external dependencies, use resource hints (preconnect, dns-prefetch)',
                'impact': 'Multiple DNS lookups and connections slow down page load'
            })
        
        # iframes warning
        if summary['iframes'] > 2:
            recommendations.append({
                'type': 'performance',
                'severity': 'low',
                'category': 'iframes',
                'issue': f'{summary["iframes"]} iframes detected',
                'suggestion': 'Minimize iframe usage, consider lazy loading iframes',
                'impact': 'iframes are resource-intensive and block page load'
            })
