# Volleyball Film Downloader

A comprehensive toolkit for downloading volleyball films from baller.tv using .m3u8 streaming links. Available as a command-line tool, desktop GUI, and web application. Perfect for coaches, players, and analysts who need to download game footage for review and analysis.

## Features

- **Three Interfaces**: Command-line tool, desktop GUI, and web application
- **Multithreaded Downloads**: Download multiple videos simultaneously (1-10 threads)
- **Individual Prefixes**: Custom naming for each video using `prefix|url` format
- **Smart Naming**: Automatically generates meaningful filenames from timestamps
- **Batch Processing**: Download multiple videos from a text file
- **URL Validation**: Ensures only valid .m3u8 URLs are processed
- **Progress Tracking**: Real-time progress bars and download logs
- **Custom Organization**: Choose output directories and add custom prefixes
- **Docker Support**: Run as containerized web application
- **Error Handling**: Robust error checking and helpful error messages

## Prerequisites

- Python 3.6 or higher
- yt-dlp library (automatically installed when you run the script)

## Quick Start

### Command Line
```bash
python volleyball_downloader.py https://ballertv.b-cdn.net/1738421469.076000iOS536432/playlist.m3u8
```

### Desktop GUI
```bash
python volleyball_downloader_gui.py
```

### Web Application
```bash
python volleyball_downloader_web.py
# Open http://localhost:5000 in your browser
```

### Docker (Web UI)
```bash
docker-compose up -d
# Access at http://localhost:5000
```

## Installation & Setup

1. **Clone or download** this script to your computer

2. **Install yt-dlp** (done automatically when you first run the script):
```bash
pip install yt-dlp
```

3. **Make sure Python is installed** - check with:
```bash
python --version
```

## Usage Examples

### Basic Usage

**Download a single video:**
```bash
python volleyball_downloader.py https://ballertv.b-cdn.net/1738421469.076000iOS536432/playlist.m3u8
```

**Download to a specific folder:**
```bash
python volleyball_downloader.py https://ballertv.b-cdn.net/your-url/playlist.m3u8 -o ./my_games
```

**Add a custom filename prefix:**
```bash
python volleyball_downloader.py https://ballertv.b-cdn.net/your-url/playlist.m3u8 -p "championship_finals"
```

### Batch Downloads

**Download multiple videos at once:**
```bash
python volleyball_downloader.py url1.m3u8 url2.m3u8 url3.m3u8
```

**Download from a text file:**
1. Create a text file (e.g., `my_games.txt`) with one URL per line:
```
https://ballertv.b-cdn.net/1738421469.076000iOS536432/playlist.m3u8
https://ballertv.b-cdn.net/1738421470.123456iOS789012/playlist.m3u8
https://ballertv.b-cdn.net/1738421471.987654iOS345678/playlist.m3u8
```

2. Run the downloader:
```bash
python volleyball_downloader.py -f my_games.txt
```

**Download with different prefixes for each video:**
1. Create a text file using the prefix format:
```
championship_finals|https://ballertv.b-cdn.net/1738421469.076000iOS536432/playlist.m3u8
semi_finals::https://ballertv.b-cdn.net/1738421470.123456iOS789012/playlist.m3u8
practice_session|https://ballertv.b-cdn.net/1738421471.987654iOS345678/playlist.m3u8
```

2. Run the downloader:
```bash
python volleyball_downloader.py -f my_games.txt
```

### Advanced Options

**Skip URL validation (for experienced users):**
```bash
python volleyball_downloader.py https://your-url.m3u8 --no-validate
```

**Combine options:**
```bash
python volleyball_downloader.py -f game_urls.txt -o ./season_2024 -p "varsity_team"
```

## Command-Line Options

| Option | Short | Description | Example |
|--------|--------|-------------|---------|
| `--help` | `-h` | Show help message | `python volleyball_downloader.py -h` |
| `--file` | `-f` | Read URLs from a text file | `-f urls.txt` |
| `--output` | `-o` | Set output directory | `-o ./downloads` |
| `--prefix` | `-p` | Add filename prefix | `-p "match1"` |
| `--no-validate` |  | Skip URL validation | `--no-validate` |

## File Naming

The script automatically creates meaningful filenames:

**Standard naming:**
- `volleyball_film_20250201_194429.mp4` (from timestamp in URL)

**With custom prefix:**
- `championship_finals_volleyball_film_20250201_194429.mp4`

**Timestamp format:** `YYYYMMDD_HHMMSS` (Year, Month, Day, Hour, Minute, Second)

## Text File Format

For batch downloads, create a simple text file:

**Basic format (no prefixes):**
```
# Championship games (comments start with #)
https://ballertv.b-cdn.net/1738421469.076000iOS536432/playlist.m3u8

# Semi-finals
https://ballertv.b-cdn.net/1738421470.123456iOS789012/playlist.m3u8

# Finals
https://ballertv.b-cdn.net/1738421471.987654iOS345678/playlist.m3u8
```

**Advanced format (with individual prefixes):**
```
# Use either | or :: to separate prefix from URL
championship_finals|https://ballertv.b-cdn.net/1738421469.076000iOS536432/playlist.m3u8
semi_finals::https://ballertv.b-cdn.net/1738421470.123456iOS789012/playlist.m3u8
practice_session|https://ballertv.b-cdn.net/1738421471.987654iOS345678/playlist.m3u8

# Mix formats - this URL will use the global prefix (if any)
https://ballertv.b-cdn.net/1738421472.111111iOS999999/playlist.m3u8
```

**Rules:**
- One URL per line
- Empty lines are ignored
- Lines starting with `#` are treated as comments
- Use `prefix|url` or `prefix::url` for individual prefixes
- Individual prefixes override the global prefix setting
- No quotes or special formatting needed

## Output

**During download, you'll see:**
```
🔍 Checking for yt-dlp...
✅ yt-dlp is available
🔍 Validating 1 URL(s)...
✅ Valid: https://ballertv.b-cdn.net/1738421469.076000iOS536432/playlist.m3u8
📁 Output directory: /path/to/downloads

🚀 Starting download of 1 video(s)...
============================================================

[1/1] Processing video...

🏐 Starting download: volleyball_film_20250201_194429
📁 Output directory: ./downloads
🔗 URL: https://ballertv.b-cdn.net/1738421469.076000iOS536432/playlist.m3u8
------------------------------------------------------------
[download] 100% of 245.67MiB in 01:23
✅ Successfully downloaded: volleyball_film_20250201_194429

============================================================
📊 DOWNLOAD SUMMARY
============================================================
✅ Successful: 1
❌ Failed: 0
📁 Output directory: /path/to/downloads

🎉 All downloads completed successfully!
```

## Troubleshooting

**Common issues and solutions:**

1. **"yt-dlp is not installed"**
   - Run: `pip install yt-dlp`

2. **"Invalid .m3u8 URL"**
   - Make sure your URL ends with `.m3u8` or contains `playlist.m3u8`
   - Check that the URL starts with `http://` or `https://`

3. **Download fails**
   - Check your internet connection
   - Verify the URL is still valid on baller.tv
   - Try running with `--no-validate` if you're sure the URL is correct

4. **Permission errors**
   - Make sure you have write access to the output directory
   - Try using a different output folder with `-o ./my_folder`

## Tips

- **Organize by team/season:** Use custom prefixes and output directories
- **Batch processing:** Save time by downloading multiple games at once
- **Keep URLs organized:** Use text files with comments to track different games
- **Check file sizes:** Large games may take time to download depending on your internet speed

## Requirements

- Python 3.6+
- yt-dlp library
- Internet connection
- Valid baller.tv .m3u8 URLs

## License

This script is provided as-is for educational and personal use. Please respect baller.tv's terms of service when downloading content.
