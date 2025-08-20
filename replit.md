# Overview

A Python application suite that downloads volleyball films from baller.tv using yt-dlp. Available as both a command-line tool and a GUI application. The tools accept .m3u8 streaming URLs and download video content locally, with support for multithreaded batch processing and custom output directories.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Core Components

**Triple Interface Architecture**: The application provides three interfaces for different deployment scenarios:

1. **Command-Line Tool** (`volleyball_downloader.py`): Single-file architecture with all functionality contained in one script. Prioritizes simplicity and ease of deployment.

2. **GUI Application** (`volleyball_downloader_gui.py`): Tkinter-based graphical interface with multithreaded downloading capabilities. Provides user-friendly interface for non-technical users.

3. **Web Application** (`volleyball_downloader_web.py`): Flask-based web interface with Socket.IO for real-time updates. Designed for containerized deployment and remote access.

**Command-Line Interface**: Built using Python's `argparse` module to handle various input methods:
- Direct URL arguments for single or multiple downloads
- File-based input for batch processing
- Output directory specification

**URL Validation System**: Implements robust validation for .m3u8 URLs to ensure only valid streaming links are processed. Uses `urllib.parse` for URL structure validation and pattern matching for .m3u8 format detection.

**Filename Extraction Logic**: Automatically generates meaningful filenames from URLs to organize downloaded content effectively.

## Technology Stack

**Python 3.6+**: Core runtime environment chosen for broad compatibility and rich standard library support.

**yt-dlp Integration**: Leverages yt-dlp as the primary download engine through subprocess calls rather than direct library integration. This approach provides:
- Robust streaming protocol support
- Built-in error handling and retry mechanisms
- Format selection capabilities
- Progress reporting

**Web Framework Stack**:
- **Flask**: Lightweight web framework for HTTP routing and template rendering
- **Flask-SocketIO**: WebSocket integration for real-time communication
- **HTML/CSS/JavaScript**: Modern responsive web interface

**Multithreaded Processing**: Both GUI and web applications implement concurrent downloading using Python's `ThreadPoolExecutor` to enable parallel downloads of multiple videos, significantly reducing total download time compared to sequential processing.

**Containerization**: Docker support with optimized Alpine Linux base image, including ffmpeg and production-ready configuration for deployment flexibility.

## Design Patterns

**Utility Functions**: Modular helper functions for URL validation and filename extraction promote code reusability and testing.

**Error Handling**: Implements defensive programming with try-catch blocks and validation checks to handle malformed URLs and download failures gracefully.

**Path Management**: Uses `pathlib.Path` for cross-platform file system operations and output directory handling.

# External Dependencies

## Required Libraries

**yt-dlp**: Primary dependency for video downloading functionality. Handles streaming protocol parsing, video extraction, and file output.

**Standard Library Modules**:
- `argparse`: Command-line argument parsing
- `subprocess`: External process execution for yt-dlp
- `urllib.parse`: URL validation and parsing
- `pathlib`: File system path operations
- `datetime`: Timestamp handling for logging/naming
- `tkinter`: GUI framework for desktop application
- `concurrent.futures`: Multithreaded download processing

**Web Dependencies**:
- `flask`: Web application framework
- `flask-socketio`: Real-time WebSocket communication
- `eventlet`: Asynchronous WSGI server

## Target Platform

**baller.tv**: Specifically designed to work with baller.tv's .m3u8 streaming infrastructure for volleyball content delivery.

## Deployment Options

**Development**: Direct Python execution for local testing and development
**Desktop**: Standalone GUI application using tkinter
**Web**: Flask-based web application with real-time updates
**Container**: Docker deployment with docker-compose for production environments
**Cloud**: Container-ready for deployment to cloud platforms (Cloud Run, ECS, Azure Container Instances)