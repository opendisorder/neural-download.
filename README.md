# 🎵 neural-download.
> Self-evolving Gemini-driven 320kbps music acquisition.

`neural-download.` is a high-fidelity media acquisition tool designed for seamless integration with AI agents. It prioritizes 320kbps audio streams, embeds metadata and album art, and returns machine-readable JSON for downstream processing.

## 🚀 Features
- **High-Fidelity**: Enforces a minimum 310kbps quality gate via `ffprobe` verification.
- **Agentic Design**: Suppresses terminal noise; communicates purely via JSON.
- **Recursive Evolution**: Optimized to be maintained and updated by LLMs (Gemini/Claude).
- **Metadata Injection**: Automatically embeds ID3 tags and high-resolution thumbnails.

## 🛠️ Requirements
- `yt-dlp`
- `ffmpeg` / `ffprobe`
- `Python 3.11+`

## 📦 Installation
```bash
git clone https://github.com/opendisorder/neural-download.git
pip install yt-dlp
```

## 🎯 Usage
```bash
python3 download.py "Artist - Song Name" ["output_directory"]
```

### Example JSON Output
```json
{
  "status": "success",
  "file_path": "/path/to/downloads/Artist - Song Name.mp3",
  "title": "Artist - Song Name",
  "bitrate_kbps": 320,
  "quality_verified": true,
  "metadata_embedded": true
}
```

## ⚖️ License
MIT. Part of the `opendisorder.` ecosystem.
