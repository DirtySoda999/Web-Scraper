# Advanced Web Scraper

## What It Is
A powerful, intelligent web scraping tool that can extract structured content from websites, handle rate limiting, manage sessions, and export data in multiple formats. Perfect for data collection, content analysis, SEO research, and competitive intelligence.

## What It Can Do
* **Intelligent Content Extraction**: Automatically parse and structure HTML content
* **Multiple Input Methods**: Single URLs, URL lists, or XML sitemaps
* **Smart Rate Limiting**: Configurable delays to respect server resources
* **Session Management**: Handle cookies and maintain sessions
* **Contact Extraction**: Find email addresses and phone numbers
* **Multiple Export Formats**: JSON, CSV, and HTML reports
* **Error Handling**: Robust error recovery and reporting
* **Content Analysis**: Extract titles, headings, links, images, forms, and tables
* **Metadata Extraction**: Parse meta tags and structured data
* **Compression Support**: Handle gzipped responses automatically
* **Custom User Agents**: Configurable browser identification

## How To Use

### Basic Scraping
```bash
# Scrape a single URL
python web_scraper.py https://example.com

# Scrape with contact extraction
python web_scraper.py https://example.com --extract-contacts

# Scrape multiple URLs from file
python web_scraper.py --urls urls.txt

# Scrape from XML sitemap
python web_scraper.py --sitemap https://example.com/sitemap.xml
```

### Advanced Options
```bash
# Custom rate limiting (2 second delay)
python web_scraper.py https://example.com --delay 2.0

# Custom timeout (60 seconds)
python web_scraper.py https://example.com --timeout 60

# Custom User-Agent
python web_scraper.py https://example.com --user-agent "MyBot/1.0"

# Skip content extraction (faster, basic info only)
python web_scraper.py https://example.com --no-content

# Quiet mode (minimal output)
python web_scraper.py https://example.com --quiet
```

### Export Options
```bash
# Export to JSON (default)
python web_scraper.py https://example.com --export results.json

# Export to CSV
python web_scraper.py https://example.com --export data.csv --format csv

# Export to HTML report
python web_scraper.py https://example.com --export report.html --format html

# Combine with other options
python web_scraper.py --urls sites.txt --extract-contacts --export contacts.json --delay 1.5
```

## Requirements
* Python 3.6+
* No additional dependencies (uses only standard library)

## Input Methods

### Single URL
```bash
python web_scraper.py https://example.com
```

### URL List File
Create a text file with one URL per line:
```
https://example.com
https://example.org
https://example.net
```

Then scrape:
```bash
python web_scraper.py --urls urls.txt
```

### XML Sitemap
```bash
python web_scraper.py --sitemap https://example.com/sitemap.xml
```

## Example Output

### Console Output
```
🚀 Starting scrape of 3 URLs...

[1/3] Scraping: https://example.com
  ✅ Success: 200 (45,234 bytes)
  📄 Title: Example Domain - Welcome to Example.com
  🔗 Links: 12
  🖼️  Images: 5
  📝 Paragraphs: 8

[2/3] Scraping: https://example.org
  ✅ Success: 200 (32,156 bytes)
  📄 Title: Example Organization - About Us
  🔗 Links: 18
  🖼️  Images: 3
  📝 Paragraphs: 12

[3/3] Scraping: https://invalid-url.com
  ❌ Error: URL Error: Name or service not known

📊 SCRAPING SUMMARY
==================================================
Total URLs: 3
Successful: 2 (66.7%)
Failed: 1 (33.3%)
Total data: 77,390 bytes (0.07 MB)
Average page size: 38,695 bytes

❌ ERRORS:
  URL Error: 1
```

### JSON Export Structure
```json
[
  {
    "url": "https://example.com",
    "timestamp": "2024-01-15T14:30:45.123456",
    "status_code": 200,
    "size": 45234,
    "success": true,
    "title": "Example Domain - Welcome",
    "headings": [
      {"level": 1, "text": "Welcome to Example"},
      {"level": 2, "text": "About Our Services"}
    ],
    "paragraphs": [
      "This is the first paragraph of content...",
      "This is the second paragraph..."
    ],
    "links": [
      {
        "url": "https://example.com/about",
        "text": "About Us",
        "title": "Learn more about us",
        "target": ""
      }
    ],
    "images": [
      {
        "src": "https://example.com/logo.png",
        "alt": "Company Logo",
        "title": "Our Logo",
        "width": "200",
        "height": "100"
      }
    ],
    "meta_tags": {
      "description": "Welcome to our example website",
      "keywords": "example, demo, website",
      "author": "Example Team"
    },
    "tables": [
      [["Header 1", "Header 2"], ["Row 1 Col 1", "Row 1 Col 2"]]
    ],
    "forms": [
      {
        "action": "/submit",
        "method": "post",
        "inputs": [
          {"type": "text", "name": "username", "value": "", "placeholder": "Enter username"}
        ]
      }
    ],
    "scripts": 3,
    "styles": 2,
    "emails": ["contact@example.com", "support@example.com"],
    "phone_numbers": ["+1-555-123-4567", "(555) 987-6543"]
  }
]
```

## Features

### Content Extraction
* **Page Title**: Extract HTML title tags
* **Headings**: All heading levels (H1-H6) with hierarchy
* **Paragraphs**: Text content from paragraph tags
* **Links**: URLs, link text, titles, and targets
* **Images**: Source URLs, alt text, titles, and dimensions
* **Meta Tags**: Description, keywords, author, and custom meta data
* **Tables**: Structured table data with headers and rows
* **Forms**: Form actions, methods, and input fields
* **Scripts & Styles**: Count of JavaScript and CSS blocks

### Contact Information
When `--extract-contacts` is used:
* **Email Addresses**: Various email formats
* **Phone Numbers**: Multiple phone number formats:
  - 123-456-7890
  - (123) 456-7890
  - 123.456.7890
  - 1234567890
  - +1 123 456 7890

### Session Management
* **Cookie Handling**: Automatic cookie extraction and reuse
* **Session Persistence**: Maintain sessions across requests
* **Custom Headers**: Support for authentication headers

### Error Handling
* **HTTP Errors**: Handle 4xx and 5xx status codes
* **Network Errors**: Timeout and connection failures
* **Content Errors**: Malformed HTML and encoding issues
* **Graceful Degradation**: Continue scraping despite individual failures

### Performance Features
* **Rate Limiting**: Configurable delays between requests
* **Timeout Control**: Prevent hanging requests
* **Compression Support**: Automatic gzip decompression
* **Memory Efficient**: Stream processing for large responses

## Command Line Options

### Input Options
```
url                     Single URL to scrape
--urls FILE             File containing URLs (one per line)
--sitemap URL           XML sitemap URL to extract URLs from
```

### Scraping Options
```
--delay SECONDS         Delay between requests (default: 1.0)
--timeout SECONDS       Request timeout (default: 30)
--user-agent STRING     Custom User-Agent string
--no-content           Skip content extraction (faster)
--extract-contacts     Extract email addresses and phone numbers
```

### Output Options
```
--export FILE          Export results to file
--format FORMAT        Export format: json, csv, html (default: json)
--quiet               Minimal console output
```

## Use Cases

### SEO Research
* **Competitor Analysis**: Analyze competitor websites
* **Content Audit**: Extract titles, headings, and meta tags
* **Link Building**: Find contact information and link opportunities
* **Site Structure**: Understand navigation and content organization

### Data Collection
* **Market Research**: Gather product information and pricing
* **Lead Generation**: Extract contact information from business directories
* **Content Aggregation**: Collect articles and blog posts
* **Price Monitoring**: Track product prices and availability

### Security Testing
* **Reconnaissance**: Gather information about target websites
* **Form Analysis**: Identify input fields and potential vulnerabilities
* **Technology Stack**: Analyze scripts and technologies used
* **Contact Discovery**: Find administrative contacts

### Content Analysis
* **Content Strategy**: Analyze content structure and topics
* **Social Media**: Extract social media links and profiles
* **Image Analysis**: Catalog images and media assets
* **Technical SEO**: Analyze meta tags and structured data

## Advanced Examples

### Comprehensive Site Analysis
```bash
# Full site analysis with contact extraction
python web_scraper.py --sitemap https://example.com/sitemap.xml \
  --extract-contacts \
  --delay 2.0 \
  --export full_analysis.json
```

### Competitor Research
```bash
# Analyze multiple competitor sites
echo "https://competitor1.com
https://competitor2.com
https://competitor3.com" > competitors.txt

python web_scraper.py --urls competitors.txt \
  --extract-contacts \
  --export competitor_analysis.html \
  --format html
```

### Quick Content Audit
```bash
# Fast content audit without full extraction
python web_scraper.py --urls pages.txt \
  --no-content \
  --delay 0.5 \
  --export quick_audit.csv \
  --format csv
```

### Lead Generation
```bash
# Extract contacts from business directory
python web_scraper.py https://directory.example.com \
  --extract-contacts \
  --user-agent "LeadBot/1.0" \
  --export leads.json \
  --quiet
```

### Large Scale Scraping
```bash
# Scrape large number of URLs with conservative rate limiting
python web_scraper.py --urls large_url_list.txt \
  --delay 3.0 \
  --timeout 60 \
  --export large_dataset.json \
  --quiet
```

## Export Formats

### JSON Format
* **Structure**: Array of objects with complete data
* **Use Case**: API integration, data processing
* **Features**: Full data preservation, nested structures

### CSV Format
* **Structure**: Flattened data with counts for complex fields
* **Use Case**: Spreadsheet analysis, reporting
* **Features**: Easy to import into Excel, Google Sheets

### HTML Format
* **Structure**: Visual report with styling
* **Use Case**: Presentations, client reports
* **Features**: Interactive links, formatted display

## Performance Tips

### Speed Optimization
* Use `--no-content` for basic information only
* Reduce `--delay` for faster scraping (respect server limits)
* Use `--quiet` mode for automated scripts
* Process smaller batches for large datasets

### Respectful Scraping
* Always check robots.txt before scraping
* Use appropriate delays (1-3 seconds recommended)
* Set reasonable timeouts
* Use descriptive User-Agent strings
* Respect rate limits and server resources

### Memory Management
* Export data regularly for large scraping jobs
* Use CSV format for memory-efficient storage
* Process URLs in batches for very large lists
* Monitor system resources during operation

## Troubleshooting

### Common Issues

**"Connection timeout"**
* Increase timeout with `--timeout 60`
* Check network connectivity
* Verify URL accessibility

**"403 Forbidden"**
* Use different User-Agent: `--user-agent "Mozilla/5.0..."`
* Check if site blocks automated requests
* Verify access permissions

**"Too many requests"**
* Increase delay: `--delay 3.0`
* Respect server rate limits
* Check robots.txt for crawl delay

**"Invalid URL format"**
* Ensure URLs include protocol (http:// or https://)
* Check for special characters in URLs
* Verify URL list file format

**"Memory error"**
* Use `--no-content` for basic scraping
* Process smaller batches
* Export data more frequently
* Monitor system memory usage

### Error Codes
* **200**: Success
* **404**: Page not found
* **403**: Access forbidden
* **500**: Server error
* **0**: Network/connection error

### Best Practices

**Before Scraping**
* Check robots.txt: `https://example.com/robots.txt`
* Review terms of service
* Test with single URL first
* Plan appropriate delays

**During Scraping**
* Monitor console output for errors
* Watch for rate limiting responses
* Be prepared to adjust delays
* Save partial results if interrupted

**After Scraping**
* Review error summary
* Validate exported data
* Respect data usage policies
* Clean and process extracted data

## Legal and Ethical Considerations

* **Respect robots.txt**: Always check and follow robots.txt directives
* **Terms of Service**: Review website terms before scraping
* **Rate Limiting**: Use appropriate delays to avoid overloading servers
* **Data Usage**: Respect copyright and data usage policies
* **Privacy**: Be mindful of personal information in scraped data
* **Attribution**: Give credit when using scraped content

This tool is designed for legitimate research, analysis, and data collection purposes. Always ensure your scraping activities comply with applicable laws and website policies.