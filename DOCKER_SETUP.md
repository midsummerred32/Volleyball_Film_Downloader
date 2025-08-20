# Docker Setup Guide

This guide shows how to run the Volleyball Film Downloader as a containerized web application.

## Quick Start with Docker

### 1. Build and Run with Docker
```bash
# Build the Docker image
docker build -t volleyball-downloader .

# Run the container
docker run -p 5000:5000 -v $(pwd)/downloads:/app/downloads volleyball-downloader
```

### 2. Using Docker Compose (Recommended)
```bash
# Start the application
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the application
docker-compose down
```

### 3. Development Mode
```bash
# Run in development mode with live reload
docker-compose --profile dev up volleyball-downloader-dev
```

## Features

The web UI provides all the features of the desktop GUI:

- **Web-based Interface**: Access from any browser at http://localhost:5000
- **Multithreaded Downloads**: Configure 1-10 concurrent downloads
- **Individual Prefixes**: Use `prefix|url` or `prefix::url` format
- **Real-time Progress**: Live progress bars and download logs
- **File Management**: Browse and download completed videos
- **URL Validation**: Verify .m3u8 links before downloading

## Usage

1. **Open your browser** to http://localhost:5000
2. **Enter URLs** in the text area (one per line)
3. **Set preferences**:
   - Output directory (defaults to ./downloads)
   - Global filename prefix (optional)
   - Number of concurrent downloads
4. **Start download** and monitor progress in real-time
5. **Download files** from the "Downloaded Files" section

## URL Formats

**Basic format:**
```
https://ballertv.b-cdn.net/1738421469.076000iOS536432/playlist.m3u8
https://ballertv.b-cdn.net/1738421470.123456iOS789012/playlist.m3u8
```

**With individual prefixes:**
```
championship_finals|https://ballertv.b-cdn.net/1738421469.076000iOS536432/playlist.m3u8
semi_finals::https://ballertv.b-cdn.net/1738421470.123456iOS789012/playlist.m3u8
practice_session|https://ballertv.b-cdn.net/1738421471.987654iOS345678/playlist.m3u8
```

## Configuration

### Environment Variables
- `PORT`: Web server port (default: 5000)
- `FLASK_ENV`: Environment mode (production/development)

### Volume Mounts
- `/app/downloads`: Where downloaded videos are stored
- Mount to local directory: `-v $(pwd)/downloads:/app/downloads`

## Deployment Options

### 1. Local Development
```bash
# Run directly with Python
pip install -r docker-requirements.txt
python volleyball_downloader_web.py
```

### 2. Production Deployment
```bash
# With Docker Compose
docker-compose up -d

# Or with Docker directly
docker run -d --name volleyball-downloader \
  -p 5000:5000 \
  -v /path/to/downloads:/app/downloads \
  --restart unless-stopped \
  volleyball-downloader
```

### 3. Cloud Deployment
The container can be deployed to:
- **Docker Hub**: Push image and deploy anywhere
- **Cloud Run**: Google Cloud serverless containers
- **AWS ECS**: Elastic Container Service
- **Azure Container Instances**: Serverless containers
- **Heroku**: Container deployment
- **DigitalOcean App Platform**: Container apps

## Security Notes

- The application runs as a non-root user inside the container
- Only port 5000 is exposed
- Downloads are stored in a mounted volume for persistence
- No sensitive data is stored in the container

## Troubleshooting

### Container won't start
```bash
# Check logs
docker-compose logs volleyball-downloader

# Rebuild image
docker-compose build --no-cache
```

### Downloads not persisting
```bash
# Ensure volume mount is correct
docker-compose down
docker-compose up -d
```

### Port already in use
```bash
# Change port in docker-compose.yml
ports:
  - "8080:5000"  # Use port 8080 instead
```

### yt-dlp errors
The container includes ffmpeg and yt-dlp. If downloads fail:
1. Check the URL format
2. Verify the baller.tv link is still valid
3. Check the download logs in the web interface

## Advanced Configuration

### Custom Dockerfile
To modify the container:
1. Edit the Dockerfile
2. Rebuild: `docker-compose build`
3. Restart: `docker-compose up -d`

### Production Web Server
For production, consider using a proper WSGI server:
```dockerfile
# Add to Dockerfile
RUN pip install gunicorn

# Change CMD to:
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "volleyball_downloader_web:app"]
```

### Resource Limits
Add to docker-compose.yml:
```yaml
services:
  volleyball-downloader:
    # ... other config
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '1.0'
```

## Integration

### API Endpoints
The web app exposes several endpoints:
- `GET /`: Main web interface
- `POST /api/validate_urls`: Validate URL list
- `GET /api/check_yt_dlp`: Check yt-dlp availability
- `GET /api/list_downloads`: List downloaded files
- `GET /downloads/<filename>`: Download files

### WebSocket Events
Real-time communication via Socket.IO:
- `start_download`: Begin download process
- `stop_download`: Cancel downloads
- `log_message`: Receive log updates
- `progress_update`: Get progress updates
- `download_finished`: Download completion