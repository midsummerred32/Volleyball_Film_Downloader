# Overview

A Python command-line application that downloads volleyball films from baller.tv using yt-dlp. The tool accepts .m3u8 streaming URLs and downloads the video content locally, with support for batch processing and custom output directories.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Core Components

**Single-File Architecture**: The application follows a simple, monolithic design with all functionality contained in `volleyball_downloader.py`. This approach prioritizes simplicity and ease of deployment over modularity.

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

## Target Platform

**baller.tv**: Specifically designed to work with baller.tv's .m3u8 streaming infrastructure for volleyball content delivery.