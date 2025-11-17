# Ubuntu_Requests

Ubuntu-Inspired Image Fetcher — "I am because we are"

This small Python utility respectfully fetches images from the web and stores them in a `Fetched_Images` folder.

Features
- Prompts for one or more image URLs (comma- or whitespace-separated).
- Uses `requests` to stream-download images and checks HTTP status.
- Validates `Content-Type` is an image/* before saving.
- Respects a size limit (default 20 MB) and avoids downloading very large files.
- Prevents duplicates by computing SHA256 of downloaded images and skipping duplicates.
- Sanitizes filenames and avoids overwriting existing files by appending suffixes.

Usage

1. Create a virtual environment (recommended):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. Install requirements:

```powershell
pip install -r requirements.txt
```

3. Run the fetcher:

```powershell
python "ubuntu_image_fetcher.py"
```

Sample Terminal Output

Welcome to the Ubuntu Image Fetcher
A tool for mindfully collecting images from the web

Please enter the image URL(s) (comma or whitespace-separated): https://example.com/ubuntu-wallpaper.jpg
Fetching: https://example.com/ubuntu-wallpaper.jpg
✓ Successfully fetched: ubuntu-wallpaper.jpg
✓ Image saved to Fetched_Images/ubuntu-wallpaper.jpg

Connection strengthened. Community enriched.

Precautions and Notes
- Always confirm you have permission to download and store images.
- The script checks `Content-Type` and `Content-Length` headers before saving.
- It sets a friendly `User-Agent` header to identify itself.

How to publish to GitHub

1. Create a new repository named `Ubuntu_Requests` on GitHub.
2. On your machine:

```powershell
git init
git add .
git commit -m "Add Ubuntu Image Fetcher"
git branch -M main
git remote add origin https://github.com/<your-username>/Ubuntu_Requests.git
git push -u origin main
```

Replace `<your-username>` with your GitHub username.
