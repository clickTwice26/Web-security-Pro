# 🛡️ WebMonitor Pro - Advanced Website Performance & Security Scanner

A comprehensive all-in-one tool for monitoring website performance, security vulnerabilities, and DNS information with a beautiful responsive frontend.

## 🚀 Features

### Performance Monitoring
- ⚡ **Real-time Performance Metrics**
  - DNS lookup time
  - TCP connection time
  - Response time tracking
  - Total page load time
  - Content size analysis
  - Redirect detection and counting

### Security Analysis
- 🔒 **SSL/TLS Certificate Validation**
  - Certificate expiration checking
  - SSL/TLS version detection
  - Certificate issuer information

- 🛡️ **Security Headers Analysis**
  - Strict-Transport-Security (HSTS)
  - Content-Security-Policy (CSP)
  - X-Frame-Options
  - X-Content-Type-Options
  - X-XSS-Protection
  - Referrer-Policy
  - Permissions-Policy

- 🔍 **Vulnerability Detection**
  - Missing security headers
  - Information disclosure (Server, X-Powered-By headers)
  - Insecure cookie configurations
  - Clickjacking vulnerabilities
  - Outdated SSL/TLS versions
  - HTTP vs HTTPS detection

- 📊 **Security Scoring System**
  - Letter grades (A+ to F)
  - Numerical score (0-100)
  - Severity-based categorization (Critical, High, Medium, Low)

### DNS Information
- 🌐 **Automatic DNS Provider Detection**
  - Identifies major providers (Cloudflare, AWS Route 53, Google Cloud DNS, etc.)
  - Custom provider detection

- 📡 **Comprehensive DNS Records**
  - A Records (IPv4)
  - AAAA Records (IPv6)
  - NS Records (Name Servers)
  - MX Records (Mail Exchange)
  - TXT Records (SPF, DKIM, etc.)
  - SOA Records (Start of Authority)
  - CNAME Records

### Resource Analysis
- 📦 **Page Resource Detection**
  - JavaScript files count
  - CSS stylesheets count
  - Images count
  - Web fonts count
  - iFrame detection

### Recommendations Engine
- 💡 **Smart Recommendations**
  - Performance optimization suggestions
  - Security improvement recommendations
  - Best practices guidance
  - Impact and fix details

### HTTP Headers
- 📋 **Complete Header Analysis**
  - All response headers displayed
  - Security-relevant headers highlighted
  - Missing headers detection

## 🎨 Frontend Features

- **Responsive Design** - Works on desktop, tablet, and mobile
- **Real-time Analysis** - Live updates during scanning
- **Visual Indicators** - Color-coded severity levels
- **Comprehensive Dashboard** - All information in one view
- **Export Ready** - Results can be easily documented

## 📋 Prerequisites

```bash
Python 3.7+
pip (Python package manager)
```

## 🔧 Installation

1. **Clone or download the project**
```bash
cd /home/raju/30_days_challenge
```

2. **Create a virtual environment** (recommended)
```bash
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

## 🎯 Dependencies

- **Flask** - Web framework
- **Requests** - HTTP library
- **BeautifulSoup4** - HTML parsing
- **dnspython** - DNS toolkit
- **Validators** - URL validation

## 🚀 Usage

1. **Start the application**
```bash
python app.py
```

2. **Access the web interface**
```
Open your browser and navigate to: http://localhost:5001
```

3. **Analyze a website**
   - Enter the URL (e.g., `example.com` or `https://example.com`)
   - Click "Scan Now"
   - Wait for the comprehensive analysis
   - Review results in organized sections

## 📊 Understanding Results

### Performance Score (0-100)
- **90-100**: Excellent
- **70-89**: Good
- **50-69**: Fair
- **0-49**: Needs Improvement

Factors affecting performance score:
- Response time (<1000ms is ideal)
- Page size (<1MB recommended)
- Number of redirects (minimize)
- Resource count (optimize)

### Security Grade (A+ to F)
- **A+/A**: Excellent security posture
- **B**: Good, minor improvements needed
- **C**: Fair, several issues to address
- **D/F**: Critical issues require immediate attention

Score breakdown:
- SSL/TLS: Up to 30 points
- Security headers: Up to 70 points

### Vulnerability Severity Levels

**Critical** 🔴
- No HTTPS encryption
- Requires immediate action

**High** 🟠
- Outdated SSL/TLS versions
- Missing critical security headers (HSTS, CSP)
- Serious security impact

**Medium** 🟡
- Missing standard security headers
- Cookie security issues
- Clickjacking vulnerabilities

**Low** 🔵
- Information disclosure
- Missing optional headers
- Minor security improvements

## 🔍 Use Cases

1. **Website Owners**
   - Monitor your site's performance
   - Ensure security best practices
   - Track improvements over time

2. **Security Professionals**
   - Quick vulnerability assessment
   - Security header validation
   - Compliance checking

3. **Developers**
   - Performance optimization
   - Debug slow endpoints
   - Validate configurations

4. **DevOps Engineers**
   - Infrastructure monitoring
   - DNS verification
   - SSL/TLS validation

## 🎨 Technology Stack

**Backend:**
- Flask (Python web framework)
- Python standard library (ssl, socket, time)

**Frontend:**
- HTML5
- TailwindCSS (Utility-first CSS)
- JavaScript (Vanilla)
- Font Awesome (Icons)

## 📁 Project Structure

```
30_days_challenge/
├── app.py                  # Main Flask application with all logic
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── templates/
│   ├── index.html         # Enhanced frontend interface
│   ├── index_backup.html  # Original template backup
│   └── index_new.html     # Development template
└── venv/                  # Virtual environment (not in repo)
```

## 🔧 Configuration

The application runs on:
- **Host**: 0.0.0.0 (accessible from network)
- **Port**: 5001
- **Debug Mode**: Enabled (disable for production)

To change port or host:
```python
# In app.py, modify the last line:
app.run(debug=True, host='0.0.0.0', port=YOUR_PORT)
```

## 🌟 Key Features Breakdown

### 1. DNS Provider Detection
Automatically identifies DNS providers from name servers:
- Cloudflare
- AWS Route 53
- Google Cloud DNS
- Azure DNS
- GoDaddy, Namecheap, and many more

### 2. Vulnerability Scanner
Checks for:
- Missing HTTPS
- Weak SSL/TLS configurations
- Missing security headers
- Information leakage
- Cookie security issues
- Clickjacking protection

### 3. Performance Analysis
Measures:
- DNS resolution time
- Connection establishment
- Time to first byte
- Full page load time
- Content size and compression

### 4. Smart Recommendations
Provides actionable advice on:
- Enabling compression
- Optimizing images
- Implementing security headers
- Reducing redirects
- Caching strategies

## 🛠️ API Endpoint

### POST `/analyze`

**Request:**
```json
{
  "url": "https://example.com"
}
```

**Response:**
```json
{
  "url": "https://example.com",
  "timestamp": "2025-11-01 15:30:00",
  "performance_score": 85,
  "dns_lookup": 45.23,
  "response_time": 234.56,
  "total_time": 456.78,
  "status_code": 200,
  "content_size": 51234,
  "content_size_readable": "50.03 KB",
  "redirect_count": 0,
  "security": {
    "grade": "A",
    "score": 80,
    "vulnerabilities": [],
    "recommendations": []
  },
  "dns_info": {
    "dns_provider": "Cloudflare",
    "a_records": ["104.21.1.1"],
    "ns_records": ["ns1.cloudflare.com"],
    ...
  },
  "resources": {
    "scripts": 5,
    "stylesheets": 3,
    "images": 12,
    ...
  },
  "headers": {...}
}
```

## 🚧 Future Enhancements

- [ ] Database integration for historical tracking
- [ ] Scheduled monitoring and alerts
- [ ] PDF report generation
- [ ] API rate limiting
- [ ] User authentication
- [ ] Multi-URL batch scanning
- [ ] Performance trending charts
- [ ] Custom security policy templates
- [ ] Webhook notifications
- [ ] Docker containerization

## 🐛 Troubleshooting

**Issue: Module not found**
```bash
# Ensure virtual environment is activated and dependencies installed
source venv/bin/activate
pip install -r requirements.txt
```

**Issue: Port already in use**
```bash
# Change port in app.py or kill existing process
lsof -ti:5001 | xargs kill -9
```

**Issue: DNS resolution fails**
```bash
# Check internet connection and DNS settings
# Some systems may require sudo for DNS queries
```

**Issue: SSL certificate verification fails**
```bash
# This might happen with self-signed certificates
# The tool will report this as a vulnerability
```

## 📝 Notes

- **Development Server**: Current setup uses Flask's built-in server. For production, use a WSGI server like Gunicorn or uWSGI.
- **No Database**: All data is generated in real-time. No persistent storage.
- **Network Access**: Requires internet connection to analyze external websites.
- **Rate Limiting**: Consider implementing rate limiting for public deployments.

## 📄 License

This project is open source and available for educational purposes.

## 👨‍💻 Author

Created for the 30 Days Challenge - Day 1
Date: November 1, 2025

## 🤝 Contributing

Suggestions and improvements are welcome! This is a learning project.

## ⚠️ Disclaimer

This tool is for educational and monitoring purposes. Always ensure you have permission to scan websites you don't own.

---

**Happy Monitoring! 🚀**
