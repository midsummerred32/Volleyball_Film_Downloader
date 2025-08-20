#!/usr/bin/env python3
"""
Volleyball Film Downloader for Baller.TV

A command-line script that uses yt-dlp to download volleyball films 
from baller.tv using .m3u8 links.

Usage:
    python volleyball_downloader.py <m3u8_url> [<m3u8_url> ...]
    python volleyball_downloader.py -f urls.txt
    python volleyball_downloader.py <m3u8_url> -o /path/to/output
"""

import argparse
import os
import sys
import re
from pathlib import Path
from urllib.parse import urlparse
import subprocess
from datetime import datetime

def validate_m3u8_url(url):
    """
    Validate if the URL is a valid .m3u8 link
    
    Args:
        url (str): URL to validate
        
    Returns:
        bool: True if valid m3u8 URL, False otherwise
    """
    try:
        parsed = urlparse(url)
        # Check if URL has proper scheme
        if not parsed.scheme in ['http', 'https']:
            return False
        # Check if URL ends with .m3u8 or contains playlist.m3u8
        if url.endswith('.m3u8') or 'playlist.m3u8' in url:
            return True
        return False
    except Exception:
        return False

def extract_filename_from_url(url):
    """
    Extract a meaningful filename from the .m3u8 URL
    
    Args:
        url (str): The m3u8 URL
        
    Returns:
        str: Generated filename
    """
    try:
        parsed = urlparse(url)
        path_parts = parsed.path.strip('/').split('/')
        
        # Look for timestamp-like patterns in the URL
        timestamp_pattern = r'(\d{10}\.\d+)'
        match = re.search(timestamp_pattern, url)
        
        if match:
            # Convert timestamp to readable format
            timestamp = float(match.group(1))
            dt = datetime.fromtimestamp(timestamp)
            return f"volleyball_film_{dt.strftime('%Y%m%d_%H%M%S')}"
        else:
            # Fallback: use part of the path or generate timestamp
            if len(path_parts) > 0 and path_parts[0]:
                base_name = path_parts[0].replace('.m3u8', '').replace('playlist', '')
                if base_name:
                    return f"volleyball_film_{base_name}"
            
            # Last resort: use current timestamp
            current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
            return f"volleyball_film_{current_time}"
    except Exception:
        # Fallback filename
        current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"volleyball_film_{current_time}"

def check_yt_dlp():
    """
    Check if yt-dlp is installed and available
    
    Returns:
        bool: True if yt-dlp is available, False otherwise
    """
    try:
        result = subprocess.run(['yt-dlp', '--version'], 
                              capture_output=True, text=True, timeout=10)
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False

def download_video(url, output_dir, filename_prefix=None):
    """
    Download a single video using yt-dlp
    
    Args:
        url (str): The m3u8 URL to download
        output_dir (str): Output directory path
        filename_prefix (str): Optional filename prefix
        
    Returns:
        bool: True if download successful, False otherwise
    """
    try:
        # Generate filename
        if filename_prefix:
            base_filename = f"{filename_prefix}_{extract_filename_from_url(url)}"
        else:
            base_filename = extract_filename_from_url(url)
        
        # Prepare yt-dlp command
        cmd = [
            'yt-dlp',
            '--no-playlist',  # Download single video only
            '--merge-output-format', 'mp4',  # Ensure mp4 output
            '--output', os.path.join(output_dir, f'{base_filename}.%(ext)s'),
            '--newline',  # Better progress display
            url
        ]
        
        print(f"\n🏐 Starting download: {base_filename}")
        print(f"📁 Output directory: {output_dir}")
        print(f"🔗 URL: {url}")
        print("-" * 60)
        
        # Execute download
        result = subprocess.run(cmd, text=True)
        
        if result.returncode == 0:
            print(f"✅ Successfully downloaded: {base_filename}")
            return True
        else:
            print(f"❌ Failed to download: {base_filename}")
            return False
            
    except Exception as e:
        print(f"❌ Error downloading {url}: {str(e)}")
        return False

def read_urls_from_file(file_path):
    """
    Read URLs from a text file
    
    Args:
        file_path (str): Path to file containing URLs
        
    Returns:
        list: List of URLs
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        return urls
    except FileNotFoundError:
        print(f"❌ File not found: {file_path}")
        return []
    except Exception as e:
        print(f"❌ Error reading file {file_path}: {str(e)}")
        return []

def main():
    """
    Main function to handle command-line arguments and orchestrate downloads
    """
    parser = argparse.ArgumentParser(
        description='Download volleyball films from baller.tv using yt-dlp',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s https://ballertv.b-cdn.net/1738421469.076000iOS536432/playlist.m3u8
  %(prog)s -f urls.txt -o ./downloads
  %(prog)s url1.m3u8 url2.m3u8 url3.m3u8 -p "match1"
        """
    )
    
    parser.add_argument('urls', nargs='*', 
                       help='One or more .m3u8 URLs to download')
    parser.add_argument('-f', '--file', 
                       help='File containing URLs (one per line)')
    parser.add_argument('-o', '--output', default='./downloads',
                       help='Output directory (default: ./downloads)')
    parser.add_argument('-p', '--prefix',
                       help='Filename prefix for downloaded videos')
    parser.add_argument('--no-validate', action='store_true',
                       help='Skip URL validation (advanced users)')
    
    args = parser.parse_args()
    
    # Check if yt-dlp is available
    print("🔍 Checking for yt-dlp...")
    if not check_yt_dlp():
        print("❌ yt-dlp is not installed or not available in PATH")
        print("📝 Please install yt-dlp using: pip install yt-dlp")
        sys.exit(1)
    print("✅ yt-dlp is available")
    
    # Collect URLs
    urls = []
    
    if args.file:
        print(f"📖 Reading URLs from file: {args.file}")
        urls.extend(read_urls_from_file(args.file))
    
    if args.urls:
        urls.extend(args.urls)
    
    if not urls:
        print("❌ No URLs provided")
        print("💡 Use -h for help")
        sys.exit(1)
    
    # Validate URLs unless skipped
    if not args.no_validate:
        print(f"🔍 Validating {len(urls)} URL(s)...")
        valid_urls = []
        for url in urls:
            if validate_m3u8_url(url):
                valid_urls.append(url)
                print(f"✅ Valid: {url}")
            else:
                print(f"❌ Invalid .m3u8 URL: {url}")
        urls = valid_urls
        
        if not urls:
            print("❌ No valid URLs found")
            sys.exit(1)
    
    # Create output directory
    output_dir = args.output
    try:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        print(f"📁 Output directory: {os.path.abspath(output_dir)}")
    except Exception as e:
        print(f"❌ Cannot create output directory {output_dir}: {str(e)}")
        sys.exit(1)
    
    # Download videos
    print(f"\n🚀 Starting download of {len(urls)} video(s)...")
    print("=" * 60)
    
    successful = 0
    failed = 0
    
    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}] Processing video...")
        if download_video(url, output_dir, args.prefix):
            successful += 1
        else:
            failed += 1
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 DOWNLOAD SUMMARY")
    print("=" * 60)
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📁 Output directory: {os.path.abspath(output_dir)}")
    
    if failed > 0:
        print(f"\n⚠️  {failed} download(s) failed. Check the URLs and your internet connection.")
        sys.exit(1)
    else:
        print(f"\n🎉 All downloads completed successfully!")

if __name__ == "__main__":
    main()
