from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import yt_dlp
import os
import tempfile
import threading
import time

app = Flask(__name__)
CORS(app)

def cleanup_later(path, delay=10):
    """Deletes a file after delay (seconds)."""
    def _cleanup():
        time.sleep(delay)
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception:
            pass
    threading.Thread(target=_cleanup, daemon=True).start()

@app.route("/")
def root():
    return jsonify({"status": "yt-dlp server is running"}), 200

@app.route("/info", methods=["POST"])
def info():
    """Return video metadata"""
    data = request.get_json(force=True) or {}
    url = data.get("url")
    if not url:
        return jsonify({"error": "Missing 'url' field"}), 400

    ydl_opts = {"skip_download": True}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
        # Simplify result
        result = {
            "id": info.get("id"),
            "title": info.get("title"),
            "uploader": info.get("uploader"),
            "duration": info.get("duration"),
            "webpage_url": info.get("webpage_url"),
            "formats": [
                {
                    "format_id": f.get("format_id"),
                    "ext": f.get("ext"),
                    "resolution": f.get("resolution"),
                    "format_note": f.get("format_note"),
                }
                for f in info.get("formats", [])[:20]
            ]
        }
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/download", methods=["POST"])
def download():
    """Download a video and return as file"""
    data = request.get_json(force=True) or {}
    url = data.get("url")
    fmt = data.get("format") or "best[ext=mp4]"

    if not url:
        return jsonify({"error": "Missing 'url' field"}), 400

    tmpdir = tempfile.mkdtemp()
    outtmpl = os.path.join(tmpdir, "%(id)s.%(ext)s")

    ydl_opts = {
        "outtmpl": outtmpl,
        "format": fmt,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filepath = ydl.prepare_filename(info)

        if not os.path.exists(filepath):
            return jsonify({"error": "Download failed"}), 500

        response = send_file(filepath, as_attachment=True)
        cleanup_later(filepath, delay=30)
        return response
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
