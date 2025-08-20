#!/usr/bin/env python3
"""
Volleyball Film Downloader Web UI for Baller.TV

A Flask web application that uses yt-dlp to download volleyball films 
from baller.tv using .m3u8 links with multithreaded downloading.
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit
import threading
import queue
import os
import sys
import re
import json
from pathlib import Path
from urllib.parse import urlparse
import subprocess
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import uuid
import signal

app = Flask(__name__)
app.config['SECRET_KEY'] = 'volleyball_downloader_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global variables
active_downloads = {}
download_queue = queue.Queue()

class DownloadManager:
    def __init__(self):
        self.is_downloading = False
        self.current_downloads = {}
        self.stats = {'successful': 0, 'failed': 0, 'total': 0}
    
    def validate_m3u8_url(self, url):
        """Validate if URL is a valid .m3u8 link"""
        try:
            parsed = urlparse(url)
            if not parsed.scheme in ['http', 'https']:
                return False
            if url.endswith('.m3u8') or 'playlist.m3u8' in url:
                return True
            return False
        except Exception:
            return False
    
    def parse_url_line(self, line):
        """Parse a line to extract URL and optional prefix"""
        line = line.strip()
        if not line or line.startswith('#'):
            return None, None
        
        # Check for prefix formats: "prefix|url" or "prefix::url"
        if '|' in line:
            parts = line.split('|', 1)
            if len(parts) == 2:
                prefix = parts[0].strip()
                url = parts[1].strip()
                return url, prefix if prefix else None
        elif '::' in line:
            parts = line.split('::', 1)
            if len(parts) == 2:
                prefix = parts[0].strip()
                url = parts[1].strip()
                return url, prefix if prefix else None
        
        return line, None
    
    def extract_filename_from_url(self, url):
        """Extract meaningful filename from URL"""
        try:
            timestamp_pattern = r'(\d{10}\.\d+)'
            match = re.search(timestamp_pattern, url)
            
            if match:
                timestamp = float(match.group(1))
                dt = datetime.fromtimestamp(timestamp)
                return f"volleyball_film_{dt.strftime('%Y%m%d_%H%M%S')}"
            else:
                current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
                return f"volleyball_film_{current_time}"
        except Exception:
            current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
            return f"volleyball_film_{current_time}"
    
    def check_yt_dlp(self):
        """Check if yt-dlp is available"""
        try:
            result = subprocess.run(['yt-dlp', '--version'], 
                                  capture_output=True, text=True, timeout=10)
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False
    
    def download_single_video(self, session_id, url, output_dir, filename_prefix=None):
        """Download a single video"""
        try:
            # Generate filename
            base_filename = self.extract_filename_from_url(url)
            if filename_prefix:
                base_filename = f"{filename_prefix}_{base_filename}"
            
            # Prepare yt-dlp command
            cmd = [
                'yt-dlp',
                '--no-playlist',
                '--merge-output-format', 'mp4',
                '--output', os.path.join(output_dir, f'{base_filename}.%(ext)s'),
                '--newline',
                url
            ]
            
            socketio.emit('log_message', {
                'message': f"🏐 Starting: {base_filename}",
                'session_id': session_id
            })
            
            # Execute download
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                socketio.emit('log_message', {
                    'message': f"✅ Downloaded: {base_filename}",
                    'session_id': session_id
                })
                return True, base_filename
            else:
                error_msg = result.stderr.strip() if result.stderr else "Unknown error"
                socketio.emit('log_message', {
                    'message': f"❌ Failed: {base_filename} - {error_msg}",
                    'session_id': session_id
                })
                return False, base_filename
                
        except Exception as e:
            socketio.emit('log_message', {
                'message': f"❌ Error downloading {url}: {str(e)}",
                'session_id': session_id
            })
            return False, url
    
    def start_downloads(self, session_id, url_data, output_dir, max_threads):
        """Start the download process"""
        self.is_downloading = True
        self.stats = {'successful': 0, 'failed': 0, 'total': len(url_data)}
        
        # Validate URLs
        valid_url_data = []
        for url, prefix in url_data:
            if self.validate_m3u8_url(url):
                valid_url_data.append((url, prefix))
            else:
                socketio.emit('log_message', {
                    'message': f"❌ Skipping invalid URL: {url[:50]}..." + (f" (prefix: {prefix})" if prefix else ""),
                    'session_id': session_id
                })
        
        if not valid_url_data:
            socketio.emit('download_error', {
                'message': "No valid URLs found",
                'session_id': session_id
            })
            return
        
        # Create output directory
        try:
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            socketio.emit('log_message', {
                'message': f"📁 Output directory: {output_dir}",
                'session_id': session_id
            })
        except Exception as e:
            socketio.emit('download_error', {
                'message': f"Cannot create output directory: {str(e)}",
                'session_id': session_id
            })
            return
        
        # Start downloads with ThreadPoolExecutor
        socketio.emit('log_message', {
            'message': f"🚀 Starting download of {len(valid_url_data)} videos with {max_threads} threads",
            'session_id': session_id
        })
        
        successful = 0
        failed = 0
        completed = 0
        
        with ThreadPoolExecutor(max_workers=max_threads) as executor:
            # Submit all download tasks
            future_to_data = {
                executor.submit(self.download_single_video, session_id, url, output_dir, prefix): (url, prefix)
                for url, prefix in valid_url_data
            }
            
            # Process completed downloads
            for future in as_completed(future_to_data):
                if not self.is_downloading:  # Check if user stopped download
                    break
                
                url, prefix = future_to_data[future]
                try:
                    success, filename = future.result()
                    completed += 1
                    
                    if success:
                        successful += 1
                    else:
                        failed += 1
                    
                    # Update progress
                    progress = (completed / len(valid_url_data)) * 100
                    socketio.emit('progress_update', {
                        'progress': progress,
                        'completed': completed,
                        'total': len(valid_url_data),
                        'session_id': session_id
                    })
                    
                except Exception as e:
                    failed += 1
                    completed += 1
                    socketio.emit('log_message', {
                        'message': f"❌ Exception processing {url}: {str(e)}",
                        'session_id': session_id
                    })
        
        # Final summary
        socketio.emit('log_message', {
            'message': "=" * 50,
            'session_id': session_id
        })
        socketio.emit('log_message', {
            'message': "📊 DOWNLOAD SUMMARY",
            'session_id': session_id
        })
        socketio.emit('log_message', {
            'message': "=" * 50,
            'session_id': session_id
        })
        socketio.emit('log_message', {
            'message': f"✅ Successful: {successful}",
            'session_id': session_id
        })
        socketio.emit('log_message', {
            'message': f"❌ Failed: {failed}",
            'session_id': session_id
        })
        socketio.emit('log_message', {
            'message': f"📁 Output: {output_dir}",
            'session_id': session_id
        })
        
        if failed == 0:
            socketio.emit('log_message', {
                'message': "🎉 All downloads completed successfully!",
                'session_id': session_id
            })
        else:
            socketio.emit('log_message', {
                'message': f"⚠️ {failed} downloads failed",
                'session_id': session_id
            })
        
        socketio.emit('download_finished', {
            'successful': successful,
            'failed': failed,
            'session_id': session_id
        })
        
        self.is_downloading = False

# Initialize download manager
download_manager = DownloadManager()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/check_yt_dlp')
def check_yt_dlp():
    """Check if yt-dlp is available"""
    return jsonify({'available': download_manager.check_yt_dlp()})

@app.route('/api/validate_urls', methods=['POST'])
def validate_urls():
    """Validate URLs"""
    data = request.json
    urls_text = data.get('urls', '')
    
    lines = urls_text.split('\n')
    url_data = []
    
    for line in lines:
        url, prefix = download_manager.parse_url_line(line)
        if url:
            url_data.append({'url': url, 'prefix': prefix, 'valid': download_manager.validate_m3u8_url(url)})
    
    valid_count = sum(1 for item in url_data if item['valid'])
    invalid_count = len(url_data) - valid_count
    
    return jsonify({
        'url_data': url_data,
        'valid_count': valid_count,
        'invalid_count': invalid_count
    })

@socketio.on('start_download')
def handle_start_download(data):
    """Handle download start request"""
    session_id = data.get('session_id', str(uuid.uuid4()))
    urls_text = data.get('urls', '')
    output_dir = data.get('output_dir', './downloads')
    global_prefix = data.get('global_prefix', '')
    max_threads = int(data.get('max_threads', 3))
    
    # Parse URLs
    lines = urls_text.split('\n')
    url_data = []
    
    for line in lines:
        url, individual_prefix = download_manager.parse_url_line(line)
        if url:
            # Use individual prefix if available, otherwise use global prefix
            final_prefix = individual_prefix if individual_prefix else (global_prefix if global_prefix else None)
            url_data.append((url, final_prefix))
    
    if not url_data:
        emit('download_error', {'message': 'No URLs provided', 'session_id': session_id})
        return
    
    # Start downloads in a separate thread
    download_thread = threading.Thread(
        target=download_manager.start_downloads,
        args=(session_id, url_data, output_dir, max_threads),
        daemon=True
    )
    download_thread.start()

@socketio.on('stop_download')
def handle_stop_download(data):
    """Handle download stop request"""
    session_id = data.get('session_id')
    download_manager.is_downloading = False
    emit('log_message', {'message': '🛑 Stopping downloads...', 'session_id': session_id})

@app.route('/downloads/<path:filename>')
def download_file(filename):
    """Serve downloaded files"""
    return send_from_directory('./downloads', filename)

@app.route('/api/list_downloads')
def list_downloads():
    """List downloaded files"""
    downloads_dir = Path('./downloads')
    if not downloads_dir.exists():
        return jsonify({'files': []})
    
    files = []
    for file_path in downloads_dir.iterdir():
        if file_path.is_file():
            stat = file_path.stat()
            files.append({
                'name': file_path.name,
                'size': stat.st_size,
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                'url': f'/downloads/{file_path.name}'
            })
    
    # Sort by modification time (newest first)
    files.sort(key=lambda x: x['modified'], reverse=True)
    return jsonify({'files': files})

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    print("Shutting down...")
    sys.exit(0)

if __name__ == '__main__':
    # Handle shutdown signals
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create downloads directory
    Path('./downloads').mkdir(exist_ok=True)
    
    # Run the app
    port = int(os.environ.get('PORT', 5000))
    host = '0.0.0.0'  # Allow external connections
    
    print(f"🏐 Volleyball Downloader Web UI starting on http://{host}:{port}")
    print("📁 Downloads will be saved to: ./downloads")
    
    socketio.run(app, host=host, port=port, debug=False, allow_unsafe_werkzeug=True, use_reloader=False, log_output=True)