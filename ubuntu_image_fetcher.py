import os
import re
import sys
import hashlib
import time
from urllib.parse import urlparse

import requests


def sanitize_filename(name: str) -> str:
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name)
    return name[:200]


def get_filename_from_cd(cd: str) -> str | None:
    if not cd:
        return None
    fname = None
    # content-disposition: attachment; filename="fname.ext"
    m = re.search(r'filename\*?=(?:UTF-8'')?"?([^";]+)"?', cd)
    if m:
        fname = m.group(1)
    return fname


def compute_existing_hashes(directory: str) -> set:
    hashes = set()
    if not os.path.isdir(directory):
        return hashes
    for fn in os.listdir(directory):
        path = os.path.join(directory, fn)
        if not os.path.isfile(path):
            continue
        try:
            h = hashlib.sha256()
            with open(path, 'rb') as f:
                for chunk in iter(lambda: f.read(8192), b''):
                    h.update(chunk)
            hashes.add(h.hexdigest())
        except Exception:
            continue
    return hashes


def parse_urls(raw: str) -> list:
    if not raw:
        return []
    # split on commas or whitespace/newlines
    parts = re.split(r"[\s,]+", raw.strip())
    return [p for p in parts if p]


def download_image(url: str, dest_dir: str, existing_hashes: set, max_size: int = 20 * 1024 * 1024) -> tuple[bool, str]:
    headers = {"User-Agent": "Ubuntu-Image-Fetcher/1.0 (+https://example.com)"}
    try:
        with requests.get(url, stream=True, timeout=15, headers=headers) as r:
            r.raise_for_status()

            ctype = r.headers.get('Content-Type', '')
            if not ctype.startswith('image/'):
                return False, f"Response Content-Type not an image: {ctype}"

            clen = r.headers.get('Content-Length')
            if clen:
                try:
                    if int(clen) > max_size:
                        return False, f"File too large ({int(clen)} bytes) — limit is {max_size} bytes"
                except ValueError:
                    pass

            cd = r.headers.get('content-disposition')
            filename = get_filename_from_cd(cd)

            if not filename:
                parsed = urlparse(url)
                filename = os.path.basename(parsed.path)

            if not filename:
                ext = ctype.split('/')[-1].split(';')[0]
                if '/' in ext or not ext:
                    ext = 'jpg'
                filename = f"downloaded_image_{int(time.time())}.{ext}"

            filename = sanitize_filename(filename)

            # ensure extension exists
            if '.' not in filename:
                ext = ctype.split('/')[-1].split(';')[0]
                filename = f"{filename}.{ext}"

            temp_path = os.path.join(dest_dir, f".tmp_{hashlib.sha1(filename.encode()).hexdigest()}")
            sha = hashlib.sha256()
            written = 0
            with open(temp_path, 'wb') as out:
                for chunk in r.iter_content(chunk_size=8192):
                    if not chunk:
                        continue
                    out.write(chunk)
                    sha.update(chunk)
                    written += len(chunk)
                    if written > max_size:
                        out.close()
                        os.remove(temp_path)
                        return False, f"Downloaded data exceeded the allowed size ({max_size})"

            digest = sha.hexdigest()
            if digest in existing_hashes:
                os.remove(temp_path)
                return False, f"Duplicate image detected (sha256: {digest})"

            final_path = os.path.join(dest_dir, filename)
            # avoid overwrite: if file exists, append a suffix
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(final_path):
                filename = f"{base}_{counter}{ext}"
                final_path = os.path.join(dest_dir, filename)
                counter += 1

            os.replace(temp_path, final_path)
            existing_hashes.add(digest)
            return True, final_path

    except requests.exceptions.RequestException as e:
        return False, f"Connection error: {e}"
    except Exception as e:
        return False, f"Error: {e}"


def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    try:
        os.makedirs('Fetched_Images', exist_ok=True)
    except Exception as e:
        print(f"✗ Could not create directory 'Fetched_Images': {e}")
        sys.exit(1)

    existing_hashes = compute_existing_hashes('Fetched_Images')

    raw = input("Please enter the image URL(s) (comma or whitespace-separated): ")
    urls = parse_urls(raw)
    if not urls:
        print("No URLs provided. Exiting.")
        return

    for url in urls:
        print(f"\nFetching: {url}")
        success, info = download_image(url, 'Fetched_Images', existing_hashes)
        if success:
            filename = os.path.basename(info)
            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {info}")
        else:
            print(f"✗ {info}")

    print('\nConnection strengthened. Community enriched.')


if __name__ == '__main__':
    main()
