import urllib.request
import os
import sys

def download_file(url, dest):
    print(f"Downloading {url} to {dest}...")
    try:
        urllib.request.urlretrieve(url, dest)
        print("Download complete.")
    except Exception as e:
        print(f"Error downloading: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: downloader.py <url> <dest>")
        sys.exit(1)
    
    download_file(sys.argv[1], sys.argv[2])
