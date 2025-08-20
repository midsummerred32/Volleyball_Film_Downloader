#!/usr/bin/env python3
"""
Volleyball Film Downloader GUI for Baller.TV

A GUI application that uses yt-dlp to download volleyball films 
from baller.tv using .m3u8 links with multithreaded downloading.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import queue
import os
import sys
import re
from pathlib import Path
from urllib.parse import urlparse
import subprocess
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

class VolleyballDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Volleyball Film Downloader")
        self.root.geometry("800x700")
        self.root.minsize(600, 500)
        
        # Variables
        self.output_dir = tk.StringVar(value="./downloads")
        self.filename_prefix = tk.StringVar()
        self.max_threads = tk.IntVar(value=3)
        self.urls = []
        self.download_queue = queue.Queue()
        self.is_downloading = False
        
        # Create GUI
        self.create_widgets()
        
        # Check yt-dlp on startup
        self.check_yt_dlp_async()
    
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="🏐 Volleyball Film Downloader", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # URLs section
        urls_frame = ttk.LabelFrame(main_frame, text="Video URLs", padding="10")
        urls_frame.grid(row=1, column=0, columnspan=3, sticky="nsew", pady=(0, 10))
        urls_frame.columnconfigure(0, weight=1)
        
        # URL input area
        url_input_frame = ttk.Frame(urls_frame)
        url_input_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        url_input_frame.columnconfigure(0, weight=1)
        
        url_label = ttk.Label(url_input_frame, text="Enter .m3u8 URLs (one per line):")
        url_label.grid(row=0, column=0, sticky=tk.W)
        
        help_label = ttk.Label(url_input_frame, text="💡 Tip: Add custom prefixes using 'prefix|url' or 'prefix::url' format", 
                              font=("Arial", 8), foreground="gray")
        help_label.grid(row=1, column=0, sticky=tk.W, pady=(2, 0))
        
        self.url_text = scrolledtext.ScrolledText(url_input_frame, height=8, width=70)
        self.url_text.grid(row=2, column=0, sticky="ew", pady=(5, 10))
        
        # URL buttons
        url_buttons_frame = ttk.Frame(urls_frame)
        url_buttons_frame.grid(row=1, column=0, sticky=tk.W)
        
        ttk.Button(url_buttons_frame, text="Load from File", 
                  command=self.load_urls_from_file).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(url_buttons_frame, text="Clear URLs", 
                  command=self.clear_urls).grid(row=0, column=1, padx=(0, 10))
        ttk.Button(url_buttons_frame, text="Validate URLs", 
                  command=self.validate_urls).grid(row=0, column=2)
        
        # Settings section
        settings_frame = ttk.LabelFrame(main_frame, text="Download Settings", padding="10")
        settings_frame.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        settings_frame.columnconfigure(1, weight=1)
        
        # Output directory
        ttk.Label(settings_frame, text="Output Directory:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        output_frame = ttk.Frame(settings_frame)
        output_frame.grid(row=0, column=1, columnspan=2, sticky="ew", pady=(0, 5))
        output_frame.columnconfigure(0, weight=1)
        
        ttk.Entry(output_frame, textvariable=self.output_dir).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ttk.Button(output_frame, text="Browse", command=self.browse_output_dir).grid(row=0, column=1)
        
        # Filename prefix
        ttk.Label(settings_frame, text="Filename Prefix:").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        ttk.Entry(settings_frame, textvariable=self.filename_prefix).grid(row=1, column=1, sticky="ew", pady=(0, 5))
        
        # Max threads
        ttk.Label(settings_frame, text="Max Concurrent Downloads:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        thread_frame = ttk.Frame(settings_frame)
        thread_frame.grid(row=2, column=1, sticky=tk.W, pady=(0, 5))
        
        ttk.Spinbox(thread_frame, from_=1, to=10, textvariable=self.max_threads, width=5).grid(row=0, column=0)
        ttk.Label(thread_frame, text="(1-10 threads)").grid(row=0, column=1, padx=(5, 0))
        
        # Download section
        download_frame = ttk.LabelFrame(main_frame, text="Download Progress", padding="10")
        download_frame.grid(row=3, column=0, columnspan=3, sticky="nsew", pady=(0, 10))
        download_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(download_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        # Status label
        self.status_label = ttk.Label(download_frame, text="Ready to download")
        self.status_label.grid(row=1, column=0, sticky=tk.W, pady=(0, 10))
        
        # Log area
        ttk.Label(download_frame, text="Download Log:").grid(row=2, column=0, sticky=tk.W)
        self.log_text = scrolledtext.ScrolledText(download_frame, height=12, width=70)
        self.log_text.grid(row=3, column=0, sticky="nsew", pady=(5, 10))
        download_frame.rowconfigure(3, weight=1)
        
        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=3, pady=(0, 10))
        
        self.download_button = ttk.Button(button_frame, text="Start Download", 
                                         command=self.start_download, style="Accent.TButton")
        self.download_button.grid(row=0, column=0, padx=(0, 10))
        
        self.stop_button = ttk.Button(button_frame, text="Stop Download", 
                                     command=self.stop_download, state="disabled")
        self.stop_button.grid(row=0, column=1, padx=(0, 10))
        
        ttk.Button(button_frame, text="Clear Log", command=self.clear_log).grid(row=0, column=2)
    
    def log_message(self, message):
        """Add message to log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def update_status(self, message):
        """Update status label"""
        self.status_label.config(text=message)
        self.root.update_idletasks()
    
    def update_progress(self, value):
        """Update progress bar"""
        self.progress_var.set(value)
        self.root.update_idletasks()
    
    def browse_output_dir(self):
        """Browse for output directory"""
        directory = filedialog.askdirectory(initialdir=self.output_dir.get())
        if directory:
            self.output_dir.set(directory)
    
    def load_urls_from_file(self):
        """Load URLs from a text file"""
        file_path = filedialog.askopenfilename(
            title="Select URL file",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Clear current content and add new
                self.url_text.delete(1.0, tk.END)
                self.url_text.insert(1.0, content)
                
                self.log_message(f"Loaded URLs from {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {str(e)}")
    
    def clear_urls(self):
        """Clear URL input area"""
        self.url_text.delete(1.0, tk.END)
        self.log_message("Cleared URL input")
    
    def clear_log(self):
        """Clear log area"""
        self.log_text.delete(1.0, tk.END)
    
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
    
    def validate_urls(self):
        """Validate all URLs in the input area"""
        content = self.url_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("Warning", "No URLs to validate")
            return
        
        lines = content.split('\n')
        url_data = []
        
        for line in lines:
            url, prefix = self.parse_url_line(line)
            if url:
                url_data.append((url, prefix))
        
        valid_count = 0
        invalid_count = 0
        
        self.log_message(f"Validating {len(url_data)} URLs...")
        
        for url, prefix in url_data:
            if self.validate_m3u8_url(url):
                valid_count += 1
                prefix_text = f" (prefix: {prefix})" if prefix else ""
                self.log_message(f"✅ Valid: {url[:50]}...{prefix_text}")
            else:
                invalid_count += 1
                prefix_text = f" (prefix: {prefix})" if prefix else ""
                self.log_message(f"❌ Invalid: {url[:50]}...{prefix_text}")
        
        self.log_message(f"Validation complete: {valid_count} valid, {invalid_count} invalid")
        
        if invalid_count > 0:
            messagebox.showwarning("Validation Results", 
                                 f"Found {invalid_count} invalid URLs. Check the log for details.")
    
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
    
    def check_yt_dlp_async(self):
        """Check yt-dlp availability in background"""
        def check():
            try:
                result = subprocess.run(['yt-dlp', '--version'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    self.root.after(0, lambda: self.log_message("✅ yt-dlp is available"))
                else:
                    self.root.after(0, lambda: self.log_message("❌ yt-dlp check failed"))
            except (subprocess.TimeoutExpired, FileNotFoundError):
                self.root.after(0, lambda: self.log_message("❌ yt-dlp not found. Install with: pip install yt-dlp"))
        
        threading.Thread(target=check, daemon=True).start()
    
    def download_single_video(self, url, output_dir, filename_prefix=None):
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
            
            self.root.after(0, lambda: self.log_message(f"🏐 Starting: {base_filename}"))
            
            # Execute download
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.root.after(0, lambda: self.log_message(f"✅ Downloaded: {base_filename}"))
                return True, base_filename
            else:
                error_msg = result.stderr.strip() if result.stderr else "Unknown error"
                self.root.after(0, lambda: self.log_message(f"❌ Failed: {base_filename} - {error_msg}"))
                return False, base_filename
                
        except Exception as e:
            self.root.after(0, lambda: self.log_message(f"❌ Error downloading {url}: {str(e)}"))
            return False, url
    
    def download_worker(self):
        """Worker thread for downloads"""
        # Get URLs and prefixes
        content = self.url_text.get(1.0, tk.END).strip()
        if not content:
            self.root.after(0, lambda: messagebox.showwarning("Warning", "No URLs provided"))
            self.root.after(0, self.download_finished)
            return
        
        lines = content.split('\n')
        url_data = []
        
        for line in lines:
            url, prefix = self.parse_url_line(line)
            if url:
                url_data.append((url, prefix))
        
        if not url_data:
            self.root.after(0, lambda: messagebox.showwarning("Warning", "No valid URLs found"))
            self.root.after(0, self.download_finished)
            return
        
        # Validate URLs
        valid_url_data = []
        global_prefix = self.filename_prefix.get() or None
        
        for url, individual_prefix in url_data:
            if self.validate_m3u8_url(url):
                # Use individual prefix if available, otherwise use global prefix
                final_prefix = individual_prefix if individual_prefix else global_prefix
                valid_url_data.append((url, final_prefix))
            else:
                self.root.after(0, lambda u=url, p=individual_prefix: 
                               self.log_message(f"❌ Skipping invalid URL: {u[:50]}..." + 
                                              (f" (prefix: {p})" if p else "")))
        
        if not valid_url_data:
            self.root.after(0, lambda: messagebox.showerror("Error", "No valid URLs found"))
            self.root.after(0, self.download_finished)
            return
        
        # Create output directory
        output_dir = self.output_dir.get()
        try:
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            self.root.after(0, lambda: self.log_message(f"📁 Output directory: {output_dir}"))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Cannot create output directory: {str(e)}"))
            self.root.after(0, self.download_finished)
            return
        
        # Start downloads with ThreadPoolExecutor
        self.root.after(0, lambda: self.log_message(f"🚀 Starting download of {len(valid_url_data)} videos with {self.max_threads.get()} threads"))
        
        successful = 0
        failed = 0
        completed = 0
        
        with ThreadPoolExecutor(max_workers=self.max_threads.get()) as executor:
            # Submit all download tasks
            future_to_data = {
                executor.submit(self.download_single_video, url, output_dir, prefix): (url, prefix)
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
                    self.root.after(0, lambda p=progress: self.update_progress(p))
                    self.root.after(0, lambda c=completed, t=len(valid_url_data): 
                                   self.update_status(f"Progress: {c}/{t} videos"))
                    
                except Exception as e:
                    failed += 1
                    completed += 1
                    self.root.after(0, lambda: self.log_message(f"❌ Exception processing {url}: {str(e)}"))
        
        # Final summary
        self.root.after(0, lambda: self.log_message("=" * 50))
        self.root.after(0, lambda: self.log_message("📊 DOWNLOAD SUMMARY"))
        self.root.after(0, lambda: self.log_message("=" * 50))
        self.root.after(0, lambda: self.log_message(f"✅ Successful: {successful}"))
        self.root.after(0, lambda: self.log_message(f"❌ Failed: {failed}"))
        self.root.after(0, lambda: self.log_message(f"📁 Output: {output_dir}"))
        
        if failed == 0:
            self.root.after(0, lambda: self.log_message("🎉 All downloads completed successfully!"))
        else:
            self.root.after(0, lambda: self.log_message(f"⚠️ {failed} downloads failed"))
        
        self.root.after(0, self.download_finished)
    
    def start_download(self):
        """Start the download process"""
        if self.is_downloading:
            return
        
        self.is_downloading = True
        self.download_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.update_status("Starting downloads...")
        self.update_progress(0)
        
        # Start download in separate thread
        download_thread = threading.Thread(target=self.download_worker, daemon=True)
        download_thread.start()
    
    def stop_download(self):
        """Stop the download process"""
        self.is_downloading = False
        self.log_message("🛑 Stopping downloads...")
        self.update_status("Stopping downloads...")
        self.download_finished()
    
    def download_finished(self):
        """Called when downloads are finished"""
        self.is_downloading = False
        self.download_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.update_status("Ready to download")
        self.update_progress(0)

def main():
    """Main function to run the GUI"""
    root = tk.Tk()
    
    # Set up styling
    style = ttk.Style()
    
    # Try to use a nice theme
    available_themes = style.theme_names()
    if 'clam' in available_themes:
        style.theme_use('clam')
    elif 'alt' in available_themes:
        style.theme_use('alt')
    
    app = VolleyballDownloaderGUI(root)
    
    # Center the window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)

if __name__ == "__main__":
    main()