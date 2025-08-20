#!/bin/bash
# Script to remove large files from Git and fix the repository

echo "Removing large files from Git tracking..."

# Remove the specific large files from Git tracking
git rm --cached downloads/championship_finals_volleyball_film_20250201_145109.mp4.part
git rm --cached downloads/championship_finals_volleyball_film_20250201_145109.mp4.ytdl

# Remove the entire downloads directory from tracking (safer approach)
git rm -r --cached downloads/ 2>/dev/null || echo "Downloads directory not in Git tracking"

# Ensure .gitignore is added
git add .gitignore

echo "Files removed from Git tracking. Now commit and push:"
echo "git commit -m 'Remove large video files and add .gitignore'"
echo "git push origin main"