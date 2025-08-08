#!/usr/bin/env python3
"""
Advanced Web Scraper
A comprehensive web scraping tool with intelligent content extraction,
rate limiting, session management, and multiple export formats.

Author: Sodamade Tools Collection
Version: 1.0.0
"""

import argparse
import json
import csv
import time
import re
import sys
import os
from urllib.parse import urljoin, urlparse, parse_qs
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
from html.parser import HTMLParser
from datetime import datetime
import gzip
import base64

class ContentExtractor(HTMLParser):
    """Intelligent HTML content extractor"""
    
    def __init__(self):
        super().__init__()
        self.reset_data()
        
    def reset_data(self):
        self.title = ""
        self.headings = []
        self.paragraphs = []
        self.links = []
        self.images = []
        self.meta_tags = {}
        self.tables = []
        self.forms = []
        self.scripts = []
        self.styles = []
        
        # Internal state
        self._current_tag = None
        self._current_data = ""
        self._in_title = False
        self._in_heading = False
        self._in_paragraph = False
        self._in_script = False
        self._in_style = False
        self._table_data = []
        self._current_row = []
        self._form_data = {}
        
    def handle_starttag(self, tag, attrs):
        self._current_tag = tag
        attrs_dict = dict(attrs)
        
        if tag == 'title':
            self._in_title = True
        elif tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            self._in_heading = True
            self._current_data = ""
        elif tag == 'p':
            self._in_paragraph = True
            self._current_data = ""
        elif tag == 'a' and 'href' in attrs_dict:
            self.links.append({
                'url': attrs_dict['href'],
                'text': '',
                'title': attrs_dict.get('title', ''),
                'target': attrs_dict.get('target', '')
            })
        elif tag == 'img':
            self.images.append({
                'src': attrs_dict.get('src', ''),
                'alt': attrs_dict.get('alt', ''),
                'title': attrs_dict.get('title', ''),
                'width': attrs_dict.get('width', ''),
                'height': attrs_dict.get('height', '')
            })
        elif tag == 'meta':
            name = attrs_dict.get('name', attrs_dict.get('property', ''))
            content = attrs_dict.get('content', '')
            if name and content:
                self.meta_tags[name] = content
        elif tag == 'table':
            self._table_data = []
        elif tag == 'tr':
            self._current_row = []
        elif tag == 'form':
            self._form_data = {
                'action': attrs_dict.get('action', ''),
                'method': attrs_dict.get('method', 'get'),
                'inputs': []
            }
        elif tag == 'input':
            if hasattr(self, '_form_data'):
                self._form_data['inputs'].append({
                    'type': attrs_dict.get('type', 'text'),
                    'name': attrs_dict.get('name', ''),
                    'value': attrs_dict.get('value', ''),
                    'placeholder': attrs_dict.get('placeholder', '')
                })
        elif tag == 'script':
            self._in_script = True
            self._current_data = ""
        elif tag == 'style':
            self._in_style = True
            self._current_data = ""
            
    def handle_endtag(self, tag):
        if tag == 'title' and self._in_title:
            self._in_title = False
        elif tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6'] and self._in_heading:
            self.headings.append({
                'level': int(tag[1]),
                'text': self._current_data.strip()
            })
            self._in_heading = False
        elif tag == 'p' and self._in_paragraph:
            text = self._current_data.strip()
            if text:
                self.paragraphs.append(text)
            self._in_paragraph = False
        elif tag == 'a' and self.links:
            self.links[-1]['text'] = self._current_data.strip()
        elif tag == 'table':
            if self._table_data:
                self.tables.append(self._table_data)
        elif tag == 'tr':
            if self._current_row:
                self._table_data.append(self._current_row)
        elif tag == 'form':
            if hasattr(self, '_form_data'):
                self.forms.append(self._form_data)
        elif tag == 'script' and self._in_script:
            self.scripts.append(self._current_data.strip())
            self._in_script = False
        elif tag == 'style' and self._in_style:
            self.styles.append(self._current_data.strip())
            self._in_style = False
            
        self._current_data = ""
        
    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif self._in_heading or self._in_paragraph or self._in_script or self._in_style:
            self._current_data += data
        elif self._current_tag == 'td' or self._current_tag == 'th':
            self._current_row.append(data.strip())
        elif self.links and not self.links[-1]['text']:
            self._current_data += data

class WebScraper:
    """Advanced web scraper with intelligent content extraction"""
    
    def __init__(self, delay=1.0, timeout=30, user_agent=None):
        self.delay = delay
        self.timeout = timeout
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        )
        self.session_cookies = {}
        self.scraped_data = []
        
    def _make_request(self, url, headers=None):
        """Make HTTP request with error handling"""
        try:
            req_headers = {'User-Agent': self.user_agent}
            if headers:
                req_headers.update(headers)
                
            # Add cookies if available
            if self.session_cookies:
                cookie_str = '; '.join([f"{k}={v}" for k, v in self.session_cookies.items()])
                req_headers['Cookie'] = cookie_str
                
            request = Request(url, headers=req_headers)
            
            with urlopen(request, timeout=self.timeout) as response:
                # Extract cookies from response
                if 'Set-Cookie' in response.headers:
                    self._parse_cookies(response.headers['Set-Cookie'])
                    
                content = response.read()
                
                # Handle gzip encoding
                if response.headers.get('Content-Encoding') == 'gzip':
                    content = gzip.decompress(content)
                    
                return {
                    'url': url,
                    'status_code': response.status,
                    'headers': dict(response.headers),
                    'content': content.decode('utf-8', errors='ignore'),
                    'size': len(content)
                }
                
        except HTTPError as e:
            return {
                'url': url,
                'status_code': e.code,
                'error': f"HTTP Error: {e.code} - {e.reason}",
                'content': '',
                'size': 0
            }
        except URLError as e:
            return {
                'url': url,
                'status_code': 0,
                'error': f"URL Error: {e.reason}",
                'content': '',
                'size': 0
            }
        except Exception as e:
            return {
                'url': url,
                'status_code': 0,
                'error': f"Request Error: {str(e)}",
                'content': '',
                'size': 0
            }
            
    def _parse_cookies(self, cookie_header):
        """Parse cookies from Set-Cookie header"""
        for cookie in cookie_header.split(','):
            if '=' in cookie:
                name, value = cookie.split('=', 1)
                name = name.strip()
                value = value.split(';')[0].strip()
                self.session_cookies[name] = value
                
    def _extract_content(self, html_content, url):
        """Extract structured content from HTML"""
        extractor = ContentExtractor()
        extractor.feed(html_content)
        
        # Convert relative URLs to absolute
        base_url = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
        
        for link in extractor.links:
            if link['url'].startswith('/'):
                link['url'] = base_url + link['url']
            elif not link['url'].startswith(('http://', 'https://')):
                link['url'] = urljoin(url, link['url'])
                
        for img in extractor.images:
            if img['src'].startswith('/'):
                img['src'] = base_url + img['src']
            elif not img['src'].startswith(('http://', 'https://')):
                img['src'] = urljoin(url, img['src'])
                
        return {
            'title': extractor.title.strip(),
            'headings': extractor.headings,
            'paragraphs': extractor.paragraphs,
            'links': extractor.links,
            'images': extractor.images,
            'meta_tags': extractor.meta_tags,
            'tables': extractor.tables,
            'forms': extractor.forms,
            'scripts': len(extractor.scripts),
            'styles': len(extractor.styles)
        }
        
    def _extract_emails(self, text):
        """Extract email addresses from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        return list(set(re.findall(email_pattern, text)))
        
    def _extract_phone_numbers(self, text):
        """Extract phone numbers from text"""
        phone_patterns = [
            r'\b\d{3}-\d{3}-\d{4}\b',  # 123-456-7890
            r'\b\(\d{3}\)\s*\d{3}-\d{4}\b',  # (123) 456-7890
            r'\b\d{3}\.\d{3}\.\d{4}\b',  # 123.456.7890
            r'\b\d{10}\b',  # 1234567890
            r'\+\d{1,3}\s*\d{3,4}\s*\d{3,4}\s*\d{3,4}\b'  # +1 123 456 7890
        ]
        
        phones = []
        for pattern in phone_patterns:
            phones.extend(re.findall(pattern, text))
        return list(set(phones))
        
    def scrape_url(self, url, extract_content=True, extract_contacts=False):
        """Scrape a single URL"""
        print(f"Scraping: {url}")
        
        # Rate limiting
        if self.delay > 0:
            time.sleep(self.delay)
            
        response = self._make_request(url)
        
        result = {
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'status_code': response['status_code'],
            'size': response['size'],
            'success': response['status_code'] == 200
        }
        
        if 'error' in response:
            result['error'] = response['error']
            print(f"  ❌ Error: {response['error']}")
        else:
            print(f"  ✅ Success: {response['status_code']} ({response['size']} bytes)")
            
            if extract_content and response['content']:
                content_data = self._extract_content(response['content'], url)
                result.update(content_data)
                
                if extract_contacts:
                    full_text = response['content']
                    result['emails'] = self._extract_emails(full_text)
                    result['phone_numbers'] = self._extract_phone_numbers(full_text)
                    
                print(f"  📄 Title: {content_data['title'][:50]}...")
                print(f"  🔗 Links: {len(content_data['links'])}")
                print(f"  🖼️  Images: {len(content_data['images'])}")
                print(f"  📝 Paragraphs: {len(content_data['paragraphs'])}")
                
        return result
        
    def scrape_urls(self, urls, extract_content=True, extract_contacts=False):
        """Scrape multiple URLs"""
        results = []
        
        print(f"🚀 Starting scrape of {len(urls)} URLs...\n")
        
        for i, url in enumerate(urls, 1):
            print(f"[{i}/{len(urls)}] ", end="")
            result = self.scrape_url(url, extract_content, extract_contacts)
            results.append(result)
            print()
            
        self.scraped_data.extend(results)
        return results
        
    def scrape_sitemap(self, sitemap_url):
        """Extract URLs from XML sitemap"""
        print(f"📋 Fetching sitemap: {sitemap_url}")
        
        response = self._make_request(sitemap_url)
        if response['status_code'] != 200:
            print(f"❌ Failed to fetch sitemap: {response.get('error', 'Unknown error')}")
            return []
            
        # Extract URLs from XML sitemap
        url_pattern = r'<loc>(.*?)</loc>'
        urls = re.findall(url_pattern, response['content'])
        
        print(f"✅ Found {len(urls)} URLs in sitemap")
        return urls
        
    def export_data(self, filename, format='json'):
        """Export scraped data to file"""
        if not self.scraped_data:
            print("❌ No data to export")
            return False
            
        try:
            if format.lower() == 'json':
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.scraped_data, f, indent=2, ensure_ascii=False)
                    
            elif format.lower() == 'csv':
                if not self.scraped_data:
                    return False
                    
                # Flatten data for CSV
                flattened_data = []
                for item in self.scraped_data:
                    flat_item = {
                        'url': item.get('url', ''),
                        'timestamp': item.get('timestamp', ''),
                        'status_code': item.get('status_code', ''),
                        'size': item.get('size', ''),
                        'success': item.get('success', ''),
                        'title': item.get('title', ''),
                        'links_count': len(item.get('links', [])),
                        'images_count': len(item.get('images', [])),
                        'paragraphs_count': len(item.get('paragraphs', [])),
                        'headings_count': len(item.get('headings', [])),
                        'forms_count': len(item.get('forms', [])),
                        'emails_count': len(item.get('emails', [])),
                        'phones_count': len(item.get('phone_numbers', [])),
                        'error': item.get('error', '')
                    }
                    flattened_data.append(flat_item)
                    
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    if flattened_data:
                        writer = csv.DictWriter(f, fieldnames=flattened_data[0].keys())
                        writer.writeheader()
                        writer.writerows(flattened_data)
                        
            elif format.lower() == 'html':
                html_content = self._generate_html_report()
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(html_content)
                    
            else:
                print(f"❌ Unsupported format: {format}")
                return False
                
            print(f"✅ Data exported to {filename} ({format.upper()} format)")
            return True
            
        except Exception as e:
            print(f"❌ Export failed: {str(e)}")
            return False
            
    def _generate_html_report(self):
        """Generate HTML report"""
        html = """
<!DOCTYPE html>
<html>
<head>
    <title>Web Scraping Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .header { background: #f0f0f0; padding: 20px; border-radius: 5px; }
        .url-block { border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 5px; }
        .success { border-left: 5px solid #4CAF50; }
        .error { border-left: 5px solid #f44336; }
        .meta { color: #666; font-size: 0.9em; }
        .content { margin-top: 10px; }
        .links, .images { margin: 10px 0; }
        .links a, .images a { display: block; margin: 2px 0; }
        table { border-collapse: collapse; width: 100%; margin: 10px 0; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🕷️ Web Scraping Report</h1>
        <p>Generated: {timestamp}</p>
        <p>Total URLs: {total_urls}</p>
        <p>Successful: {successful}</p>
        <p>Failed: {failed}</p>
    </div>
""".format(
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_urls=len(self.scraped_data),
            successful=sum(1 for item in self.scraped_data if item.get('success')),
            failed=sum(1 for item in self.scraped_data if not item.get('success'))
        )
        
        for item in self.scraped_data:
            status_class = 'success' if item.get('success') else 'error'
            
            html += f"""
    <div class="url-block {status_class}">
        <h3>{item.get('title', 'No Title')}</h3>
        <div class="meta">
            <strong>URL:</strong> <a href="{item.get('url', '')}" target="_blank">{item.get('url', '')}</a><br>
            <strong>Status:</strong> {item.get('status_code', 'N/A')}<br>
            <strong>Size:</strong> {item.get('size', 0)} bytes<br>
            <strong>Timestamp:</strong> {item.get('timestamp', 'N/A')}
        </div>
"""
            
            if item.get('error'):
                html += f"<div class='error'><strong>Error:</strong> {item['error']}</div>"
                
            if item.get('links'):
                html += f"<div class='links'><strong>Links ({len(item['links'])}):</strong><br>"
                for link in item['links'][:10]:  # Show first 10 links
                    html += f"<a href='{link['url']}' target='_blank'>{link['text'] or link['url']}</a><br>"
                if len(item['links']) > 10:
                    html += f"... and {len(item['links']) - 10} more<br>"
                html += "</div>"
                
            if item.get('images'):
                html += f"<div class='images'><strong>Images ({len(item['images'])}):</strong><br>"
                for img in item['images'][:5]:  # Show first 5 images
                    html += f"<a href='{img['src']}' target='_blank'>{img['alt'] or img['src']}</a><br>"
                if len(item['images']) > 5:
                    html += f"... and {len(item['images']) - 5} more<br>"
                html += "</div>"
                
            html += "</div>"
            
        html += """
</body>
</html>
"""
        return html
        
    def print_summary(self):
        """Print scraping summary"""
        if not self.scraped_data:
            print("📊 No data scraped yet")
            return
            
        total = len(self.scraped_data)
        successful = sum(1 for item in self.scraped_data if item.get('success'))
        failed = total - successful
        total_size = sum(item.get('size', 0) for item in self.scraped_data)
        
        print(f"\n📊 SCRAPING SUMMARY")
        print(f"{'='*50}")
        print(f"Total URLs: {total}")
        print(f"Successful: {successful} ({successful/total*100:.1f}%)")
        print(f"Failed: {failed} ({failed/total*100:.1f}%)")
        print(f"Total data: {total_size:,} bytes ({total_size/1024/1024:.2f} MB)")
        
        if successful > 0:
            avg_size = total_size / successful
            print(f"Average page size: {avg_size:,.0f} bytes")
            
        # Show error summary
        if failed > 0:
            print(f"\n❌ ERRORS:")
            error_counts = {}
            for item in self.scraped_data:
                if not item.get('success') and 'error' in item:
                    error_type = item['error'].split(':')[0]
                    error_counts[error_type] = error_counts.get(error_type, 0) + 1
                    
            for error, count in error_counts.items():
                print(f"  {error}: {count}")

def main():
    parser = argparse.ArgumentParser(
        description="Advanced Web Scraper with intelligent content extraction",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python web_scraper.py https://example.com
  python web_scraper.py https://example.com --extract-contacts --export results.json
  python web_scraper.py --sitemap https://example.com/sitemap.xml --delay 2
  python web_scraper.py --urls urls.txt --format csv --export scraped_data.csv
  python web_scraper.py https://example.com --no-content --export basic.json
        """
    )
    
    # Input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('url', nargs='?', help='Single URL to scrape')
    input_group.add_argument('--urls', help='File containing URLs (one per line)')
    input_group.add_argument('--sitemap', help='XML sitemap URL to extract URLs from')
    
    # Scraping options
    parser.add_argument('--delay', type=float, default=1.0,
                       help='Delay between requests in seconds (default: 1.0)')
    parser.add_argument('--timeout', type=int, default=30,
                       help='Request timeout in seconds (default: 30)')
    parser.add_argument('--user-agent', help='Custom User-Agent string')
    parser.add_argument('--no-content', action='store_true',
                       help='Skip content extraction (faster, basic info only)')
    parser.add_argument('--extract-contacts', action='store_true',
                       help='Extract email addresses and phone numbers')
    
    # Export options
    parser.add_argument('--export', help='Export results to file')
    parser.add_argument('--format', choices=['json', 'csv', 'html'], default='json',
                       help='Export format (default: json)')
    parser.add_argument('--quiet', action='store_true',
                       help='Minimal output')
    
    args = parser.parse_args()
    
    # Initialize scraper
    scraper = WebScraper(
        delay=args.delay,
        timeout=args.timeout,
        user_agent=args.user_agent
    )
    
    # Determine URLs to scrape
    urls = []
    
    if args.url:
        urls = [args.url]
    elif args.urls:
        try:
            with open(args.urls, 'r', encoding='utf-8') as f:
                urls = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            print(f"❌ File not found: {args.urls}")
            sys.exit(1)
    elif args.sitemap:
        urls = scraper.scrape_sitemap(args.sitemap)
        if not urls:
            sys.exit(1)
            
    if not urls:
        print("❌ No URLs to scrape")
        sys.exit(1)
        
    # Perform scraping
    try:
        results = scraper.scrape_urls(
            urls,
            extract_content=not args.no_content,
            extract_contacts=args.extract_contacts
        )
        
        # Print summary
        if not args.quiet:
            scraper.print_summary()
            
        # Export results
        if args.export:
            scraper.export_data(args.export, args.format)
            
    except KeyboardInterrupt:
        print("\n⏹️  Scraping interrupted by user")
        if scraper.scraped_data and args.export:
            print("💾 Saving partial results...")
            scraper.export_data(args.export, args.format)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Scraping failed: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()