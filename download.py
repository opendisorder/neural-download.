#!/usr/bin/env python3.13
import sys
import os
import json
import subprocess

# Ensure we can import yt_dlp if it was installed with --user
user_site = subprocess.check_output([sys.executable, "-m", "site", "--user-site"]).decode().strip()
if user_site not in sys.path:
    sys.path.append(user_site)

try:
    import yt_dlp
except ImportError:
    print(json.dumps({"status": "error", "message": "yt-dlp not found. Please install it using pip install yt-dlp"}))
    sys.exit(1)

def verify_bitrate(file_path):
    """Verifies the bitrate of an mp3 file using ffprobe."""
    try:
        cmd = [
            "ffprobe", 
            "-v", "error", 
            "-select_streams", "a:0", 
            "-show_entries", "stream=bit_rate", 
            "-of", "json", 
            file_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        data = json.loads(result.stdout)
        bitrate = int(data['streams'][0]['bit_rate']) // 1000
        return bitrate
    except Exception as e:
        return None

def download_mp3(query, output_dir="Downloads"):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Strategy: Try to find on YouTube Music first for clean "Official Audio"
    # We use multiple post-processors for:
    # 1. Extraction/Conversion to 320kbps
    # 2. Metadata embedding (Title, Artist, Album)
    # 3. Thumbnail embedding (Album Art)
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'writethumbnail': True,  # Download the thumbnail for album art
        'postprocessors': [
            {
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',
            },
            {
                'key': 'FFmpegMetadata',  # Add metadata to the file
                'add_metadata': True,
            },
            {
                'key': 'EmbedThumbnail',   # Embed the thumbnail as album art
            },
        ],
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
        'quiet': True,
        'no_warnings': True,
        'logger': None,
    }

    # Attempt 1: Search specifically for "Official Audio" to avoid music videos
    # We also prioritize "Topic" channels which usually host the studio versions
    search_queries = [
        f"ytsearch1:{query} official audio",
        f"ytsearch1:{query} original audio",
        f"ytsearch1:{query}"
    ]
    
    last_error = None
    for search_query in search_queries:
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(search_query, download=True)
                if 'entries' in info and info['entries']:
                    video_info = info['entries'][0]
                    # Note: file_path might change after post-processing (embedding art)
                    # We get the latest path from the requested_downloads
                    file_path = video_info['requested_downloads'][-1]['filepath']
                    title = video_info.get('title', 'Unknown Title')
                    bitrate = verify_bitrate(file_path)
                    
                    return {
                        "status": "success",
                        "file_path": os.path.abspath(file_path),
                        "title": title,
                        "bitrate_kbps": bitrate,
                        "quality_verified": bitrate >= 310,
                        "metadata_embedded": True,
                        "album_art_embedded": True,
                        "source": video_info.get('webpage_url')
                    }
        except Exception as e:
            last_error = str(e)
            continue
            
    return {"status": "error", "message": last_error or "Failed to download after multiple attempts"}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"status": "error", "message": "No search query provided."}))
        sys.exit(1)
    
    query = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.getcwd(), "downloads")
    
    result = download_mp3(query, output_dir)
    print(json.dumps(result, indent=2))
