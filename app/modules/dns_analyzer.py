"""
DNS Analyzer Module
Comprehensive DNS analysis and provider detection
"""
import dns.resolver
import socket
from typing import Dict, List, Any
from urllib.parse import urlparse


class DNSAnalyzer:
    """Analyzes DNS configuration and identifies providers"""
    
    def __init__(self, timeout=5):
        self.timeout = timeout
        self.resolver = dns.resolver.Resolver()
        self.resolver.timeout = timeout
        self.resolver.lifetime = timeout
        
    def analyze(self, url: str) -> Dict[str, Any]:
        """Perform comprehensive DNS analysis"""
        # Extract domain from URL
        parsed = urlparse(url if url.startswith('http') else f'https://{url}')
        domain = parsed.netloc.split(':')[0]
        
        # Remove www. if present for better record detection
        clean_domain = domain.replace('www.', '') if domain.startswith('www.') else domain
        
        results = {
            'domain': domain,
            'clean_domain': clean_domain,
            'dns_provider': 'Unknown',
            'records': {
                'a': [],
                'aaaa': [],
                'mx': [],
                'ns': [],
                'txt': [],
                'cname': [],
                'soa': None
            },
            'analysis': {
                'ipv6_enabled': False,
                'email_configured': False,
                'spf_record': False,
                'dmarc_record': False,
                'dkim_configured': False
            },
            'issues': [],
            'recommendations': []
        }
        
        # Query all DNS records
        results['records']['a'] = self._query_a_records(domain)
        results['records']['aaaa'] = self._query_aaaa_records(domain)
        results['records']['mx'] = self._query_mx_records(clean_domain)
        results['records']['ns'] = self._query_ns_records(clean_domain)
        results['records']['txt'] = self._query_txt_records(clean_domain)
        results['records']['cname'] = self._query_cname_records(domain)
        results['records']['soa'] = self._query_soa_record(clean_domain)
        
        # Identify DNS provider
        if results['records']['ns']:
            results['dns_provider'] = self._identify_provider(results['records']['ns'])
        
        # Analyze records
        self._analyze_records(results)
        
        return results
    
    def _query_a_records(self, domain: str) -> List[str]:
        """Query A (IPv4) records"""
        try:
            answers = dns.resolver.resolve(domain, 'A')
            return [str(rdata) for rdata in answers]
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers, Exception):
            return []
    
    def _query_aaaa_records(self, domain: str) -> List[str]:
        """Query AAAA (IPv6) records"""
        try:
            answers = dns.resolver.resolve(domain, 'AAAA')
            return [str(rdata) for rdata in answers]
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers, Exception):
            return []
    
    def _query_mx_records(self, domain: str) -> List[Dict[str, Any]]:
        """Query MX (Mail Exchange) records"""
        try:
            answers = dns.resolver.resolve(domain, 'MX')
            return [
                {
                    'priority': rdata.preference,
                    'server': str(rdata.exchange).rstrip('.')
                }
                for rdata in answers
            ]
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers, Exception):
            return []
    
    def _query_ns_records(self, domain: str) -> List[str]:
        """Query NS (Name Server) records"""
        try:
            answers = dns.resolver.resolve(domain, 'NS')
            return [str(rdata).rstrip('.') for rdata in answers]
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers, Exception):
            return []
    
    def _query_txt_records(self, domain: str) -> List[str]:
        """Query TXT records"""
        try:
            answers = dns.resolver.resolve(domain, 'TXT')
            return [str(rdata).replace('"', '') for rdata in answers]
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers, Exception):
            return []
    
    def _query_cname_records(self, domain: str) -> List[str]:
        """Query CNAME records"""
        try:
            answers = dns.resolver.resolve(domain, 'CNAME')
            return [str(rdata).rstrip('.') for rdata in answers]
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers, Exception):
            return []
    
    def _query_soa_record(self, domain: str) -> Dict[str, Any]:
        """Query SOA (Start of Authority) record"""
        try:
            answers = dns.resolver.resolve(domain, 'SOA')
            soa = answers[0]
            return {
                'primary_ns': str(soa.mname).rstrip('.'),
                'admin_email': str(soa.rname).rstrip('.'),
                'serial': soa.serial,
                'refresh': soa.refresh,
                'retry': soa.retry,
                'expire': soa.expire,
                'minimum_ttl': soa.minimum
            }
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers, Exception):
            return None
    
    def _identify_provider(self, nameservers: List[str]) -> str:
        """Identify DNS provider from nameservers"""
        if not nameservers:
            return 'Unknown'
        
        ns_string = ' '.join(nameservers).lower()
        
        # Comprehensive DNS provider detection
        providers = {
            'Cloudflare': ['cloudflare.com', 'ns.cloudflare.com', 'cloudflare.net'],
            'Amazon Route 53': ['awsdns', 'amazonaws.com'],
            'Google Cloud DNS': ['googledomains.com', 'google.com', 'ns-cloud'],
            'Microsoft Azure DNS': ['azure-dns.com', 'azure-dns.net', 'azure-dns.org', 'azure-dns.info'],
            'GoDaddy': ['domaincontrol.com', 'godaddy.com'],
            'Namecheap': ['namecheaphosting.com', 'registrar-servers.com'],
            'DigitalOcean': ['digitalocean.com', 'ns.digitalocean.com'],
            'Cloudns': ['cloudns.net'],
            'DNS Made Easy': ['dnsmadeeasy.com'],
            'Dyn': ['dynect.net'],
            'NS1': ['nsone.net'],
            'Akamai': ['akam.net', 'akamai.net', 'akamai.com'],
            'Linode': ['linode.com'],
            'Vultr': ['vultr.com'],
            'Hetzner': ['hetzner.com', 'hetzner.de'],
            'OVH': ['ovh.net', 'ovh.com'],
            'Bluehost': ['bluehost.com'],
            'HostGator': ['hostgator.com'],
            'DreamHost': ['dreamhost.com'],
            'Squarespace': ['squarespace.com'],
            'Network Solutions': ['worldnic.com'],
            'Rackspace': ['rackspace.com'],
            'Hurricane Electric': ['he.net'],
            'Gandi': ['gandi.net'],
            'Hover': ['hover.com'],
            'Register.com': ['register.com'],
            'Verisign': ['verisign-grs.com'],
            'ClouDNS': ['cloudns.net'],
            'AWS': ['awsdns'],
            'Alibaba Cloud': ['alibabacloud.com', 'alibabadns.com']
        }
        
        for provider, keywords in providers.items():
            for keyword in keywords:
                if keyword in ns_string:
                    return provider
        
        # If no match, return first nameserver
        return f'Custom DNS ({nameservers[0][:40]}...)'
    
    def _analyze_records(self, results: Dict):
        """Analyze DNS records and generate recommendations"""
        records = results['records']
        analysis = results['analysis']
        issues = results['issues']
        recommendations = results['recommendations']
        
        # Check IPv6 support
        if records['aaaa']:
            analysis['ipv6_enabled'] = True
        else:
            recommendations.append({
                'type': 'dns',
                'severity': 'low',
                'category': 'IPv6',
                'issue': 'No IPv6 (AAAA) records found',
                'suggestion': 'Consider adding IPv6 support for future compatibility',
                'impact': 'Not accessible via IPv6'
            })
        
        # Check email configuration
        if records['mx']:
            analysis['email_configured'] = True
        else:
            issues.append({
                'type': 'dns',
                'severity': 'info',
                'category': 'Email',
                'issue': 'No MX records found',
                'note': 'Normal if email is not used for this domain'
            })
        
        # Check SPF record
        txt_records = ' '.join(records['txt']).lower()
        if 'v=spf1' in txt_records:
            analysis['spf_record'] = True
        elif records['mx']:  # Only recommend if email is configured
            recommendations.append({
                'type': 'dns',
                'severity': 'medium',
                'category': 'Email Security',
                'issue': 'No SPF record found',
                'suggestion': 'Add SPF record to prevent email spoofing',
                'impact': 'Emails may be marked as spam or rejected'
            })
        
        # Check DMARC record
        try:
            dmarc_domain = f'_dmarc.{results["clean_domain"]}'
            dmarc_records = self._query_txt_records(dmarc_domain)
            if any('v=DMARC1' in record for record in dmarc_records):
                analysis['dmarc_record'] = True
        except:
            pass
        
        if not analysis['dmarc_record'] and records['mx']:
            recommendations.append({
                'type': 'dns',
                'severity': 'medium',
                'category': 'Email Security',
                'issue': 'No DMARC record found',
                'suggestion': 'Add DMARC record to protect against email spoofing',
                'impact': 'Email security not optimized'
            })
        
        # Check if A record exists
        if not records['a']:
            issues.append({
                'type': 'dns',
                'severity': 'high',
                'category': 'DNS Configuration',
                'issue': 'No A records found',
                'note': 'Domain may not be accessible'
            })
        
        # Check nameserver redundancy
        if len(records['ns']) < 2:
            recommendations.append({
                'type': 'dns',
                'severity': 'medium',
                'category': 'Reliability',
                'issue': f'Only {len(records["ns"])} nameserver(s) configured',
                'suggestion': 'Configure at least 2 nameservers for redundancy',
                'impact': 'Single point of failure for DNS'
            })
        
        # Analyze SOA record
        if records['soa']:
            soa = records['soa']
            
            # Check refresh interval
            if soa['refresh'] > 86400:  # More than 1 day
                recommendations.append({
                    'type': 'dns',
                    'severity': 'low',
                    'category': 'DNS Configuration',
                    'issue': f'SOA refresh interval is high: {soa["refresh"]} seconds',
                    'suggestion': 'Consider reducing refresh interval for faster DNS propagation',
                    'impact': 'DNS changes may take longer to propagate'
                })
            
            # Check retry interval
            if soa['retry'] > soa['refresh']:
                issues.append({
                    'type': 'dns',
                    'severity': 'low',
                    'category': 'DNS Configuration',
                    'issue': 'SOA retry interval is greater than refresh interval',
                    'note': 'This is unusual and may indicate misconfiguration'
                })
