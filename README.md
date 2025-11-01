# WebMonitor Pro 🛡️

An all-in-one website performance and security monitoring tool built with Flask, Jinja2, and TailwindCSS. Monitor website speed, analyze security vulnerabilities, check DNS records, inspect HTTP headers, and test endpoint performance - all from a beautiful, responsive web interface.

## 🌟 Features

### Performance Analysis
- **DNS Lookup Time** - Measure DNS resolution speed
- **Response Time** - Track HTTP response times
- **Total Load Time** - Complete page load duration
- **Content Size** - Analyze page weight
- **Resource Detection** - Identify scripts, stylesheets, and images
- **Status Code Monitoring** - HTTP response status tracking

### Security Analysis
- **HTTPS Detection** - Verify SSL/TLS encryption
- **SSL Certificate Validation** - Check certificate validity and expiration
- **Security Headers Audit** - Inspect critical security headers:
  - Strict-Transport-Security (HSTS)
  - X-Content-Type-Options
  - X-Frame-Options
  - X-XSS-Protection
  - Content-Security-Policy
  - Referrer-Policy
  - Permissions-Policy
- **Vulnerability Detection** - Identify common security issues
- **Recommendations** - Get actionable security improvements

### DNS Information
- **A Records** - IPv4 addresses
- **AAAA Records** - IPv6 addresses
- **MX Records** - Mail server configuration
- **NS Records** - Name server details
- **TXT Records** - Domain text records
- **CNAME Records** - Canonical name records

### HTTP Headers Analysis
- **Response Headers** - Complete header inspection
- **Cookie Analysis** - Security attributes (Secure, HttpOnly)
- **Redirect Chain** - Track URL redirections
- **Header Recommendations** - Security best practices

### Endpoint Testing
- **Multiple HTTP Methods** - GET, POST, PUT, DELETE support
- **Response Time** - API endpoint performance
- **Status Codes** - Response validation
- **Content Analysis** - Response size and type

### Full Scan
- Run all checks simultaneously
- Comprehensive website audit
- Complete performance and security overview

## 📋 Requirements

- Python 3.7+
- Flask
- Modern web browser

## 🚀 Installation

1. **Clone or navigate to the project directory:**
```bash
cd /home/raju/30_days_challenge
```

2. **Create a virtual environment (recommended):**
```bash
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate  # On Windows
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## 💻 Usage

1. **Start the Flask application:**
```bash
python app.py
```

2. **Open your browser and navigate to:**
```
http://localhost:5000
```

3. **Enter a URL to monitor:**
   - Format: `https://example.com` or just `example.com`
   - The tool will automatically handle URL formatting

4. **Choose your analysis type:**
   - **Full Scan** - Complete analysis (recommended for first-time scans)
   - **Performance** - Speed and loading metrics
   - **Security** - SSL and security headers
   - **DNS** - Domain name system records
   - **Headers** - HTTP headers and cookies
   - **Endpoint** - Specific API endpoint testing

## 🎯 Use Cases

### For Developers
- Debug slow loading websites
- Identify performance bottlenecks
- Validate API endpoint performance
- Test different environments (dev, staging, production)

### For Security Engineers
- Audit website security posture
- Check SSL/TLS configuration
- Verify security header implementation
- Identify vulnerabilities and misconfigurations

### For DevOps
- Monitor DNS configuration
- Track redirect chains
- Analyze response times across regions
- Validate deployment configurations

### For Web Administrators
- Regular website health checks
- Performance baseline monitoring
- Security compliance verification
- Quick troubleshooting tool

## 📊 Understanding the Results

### Performance Metrics
- **Green** (< 200ms): Excellent performance
- **Yellow** (200-500ms): Good performance
- **Orange** (500-1000ms): Average performance
- **Red** (> 1000ms): Poor performance - needs optimization

### Security Status
- **Green checkmark**: Security feature properly configured
- **Red X**: Security issue detected
- Follow recommendations to improve security posture

## 🛠️ API Endpoints

The tool provides RESTful API endpoints for programmatic access:

### POST /api/performance
Check website performance metrics.
```json
{
  "url": "https://example.com"
}
```

### POST /api/security
Analyze security features.
```json
{
  "url": "https://example.com"
}
```

### POST /api/dns
Get DNS information.
```json
{
  "url": "example.com"
}
```

### POST /api/headers
Analyze HTTP headers.
```json
{
  "url": "https://example.com"
}
```

### POST /api/endpoint
Test specific endpoint.
```json
{
  "url": "https://api.example.com/endpoint",
  "method": "GET"
}
```

### POST /api/full-scan
Run comprehensive analysis.
```json
{
  "url": "https://example.com"
}
```

## 🔧 Configuration

### Timeout Settings
Default timeout is 30 seconds for performance checks and 10 seconds for security checks. Modify in `app.py`:

```python
response = requests.get(url, timeout=30)  # Change timeout value
```

### Resource Limits
By default, the tool displays up to 10 resources of each type. Modify in `app.py`:

```python
for script in scripts[:10]:  # Change limit
```

## 🎨 Customization

### Styling
The application uses TailwindCSS via CDN. To customize:
1. Modify the TailwindCSS classes in `templates/index.html`
2. Add custom CSS in the `<style>` section
3. Adjust color schemes using Tailwind color utilities

### Adding New Checks
To add new monitoring features:
1. Create a new function in `app.py`
2. Add a new API route
3. Create display function in `templates/index.html`
4. Add button and result section to the UI

## 🐛 Troubleshooting

### Connection Errors
- Ensure the target website is accessible
- Check your internet connection
- Some websites may block automated requests

### SSL Errors
- Website may have invalid or expired certificate
- Self-signed certificates will show as invalid
- Check if HTTPS is properly configured on the target

### DNS Errors
- Domain may not exist
- DNS records may not be configured
- Some record types may not be available

### Timeout Issues
- Increase timeout values for slow websites
- Check network latency
- Some websites may have rate limiting

## 📝 Examples

### Example 1: Check Your Website Performance
```
1. Enter URL: https://yourwebsite.com
2. Click "Performance"
3. Review DNS lookup, response time, and total time
4. Check content size and resources
5. Optimize based on metrics
```

### Example 2: Security Audit
```
1. Enter URL: https://yourwebsite.com
2. Click "Security"
3. Review HTTPS status and SSL certificate
4. Check security headers
5. Implement missing headers based on recommendations
```

### Example 3: API Endpoint Testing
```
1. Enter URL: https://api.yourwebsite.com/users
2. Click "Endpoint"
3. Review response time and status code
4. Check content type and size
5. Monitor for performance degradation
```

## 🚦 Best Practices

1. **Regular Monitoring** - Schedule periodic scans to track changes over time
2. **Baseline Metrics** - Record initial metrics for comparison
3. **Security First** - Address all security vulnerabilities immediately
4. **Performance Budget** - Set performance targets and monitor compliance
5. **DNS Verification** - Ensure DNS records are correctly configured
6. **Header Hygiene** - Keep security headers up to date

## 🔒 Security & Privacy

- All analysis is performed server-side
- No data is stored or logged (no database)
- Direct connections to target websites
- Use responsibly and only on websites you own or have permission to test

## 🤝 Contributing

This is a standalone monitoring tool. To enhance:
1. Add new monitoring features
2. Improve UI/UX
3. Add export functionality (PDF, JSON)
4. Implement historical tracking
5. Add alerting capabilities

## 📜 License

This project is open source and available for personal and commercial use.

## 🙏 Acknowledgments

Built with:
- [Flask](https://flask.palletsprojects.com/) - Web framework
- [TailwindCSS](https://tailwindcss.com/) - CSS framework
- [Font Awesome](https://fontawesome.com/) - Icons
- [Requests](https://requests.readthedocs.io/) - HTTP library
- [dnspython](https://www.dnspython.org/) - DNS toolkit
- [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) - HTML parsing

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the code comments in `app.py`
3. Inspect browser console for JavaScript errors
4. Verify network connectivity

## 🗺️ Roadmap

Future enhancements:
- [ ] Historical data tracking with optional database
- [ ] Export reports (PDF, CSV, JSON)
- [ ] Scheduled monitoring with email alerts
- [ ] Performance comparison charts
- [ ] Mobile app version
- [ ] Multi-URL batch testing
- [ ] Custom security rules
- [ ] API rate limiting
- [ ] User authentication
- [ ] Dark mode toggle

---

**Made with ❤️ using Flask, Jinja2, and TailwindCSS**

**No database required - Lightweight and fast!**
