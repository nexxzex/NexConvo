"""
NexConvo backend.
Setup:
    pip install flask flask-cors yt-dlp
    Install ffmpeg and make sure it is on PATH (needed for MP3/M4A conversion and merging 1080p+ video).
Run:
    python server.py   ->  http://localhost:5000
Then open index.html in your browser.
"""
import os, tempfile, shutil, glob, re
from urllib.parse import quote
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app)

def fmt_duration(s):
    s = int(s or 0)
    h, m, sec = s // 3600, (s % 3600) // 60, s % 60
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"

@app.get("/api/info")
def info():
    url = request.args.get("url", "")
    try:
        with yt_dlp.YoutubeDL({"quiet": True, "skip_download": True, "noplaylist": True}) as ydl:
            d = ydl.extract_info(url, download=False)
        return jsonify(title=d.get("title"), thumbnail=d.get("thumbnail"),
                       duration_str=fmt_duration(d.get("duration")))
    except Exception as e:
        return jsonify(error=str(e)), 400

@app.post("/api/download")
def download():
    data = request.get_json(force=True)
    url = data.get("url", "")
    tmp = tempfile.mkdtemp(prefix="nexconvo_")
    out = os.path.join(tmp, "%(title).150B.%(ext)s")
    base = {"outtmpl": out, "quiet": True, "noplaylist": True, "restrictfilenames": False}

    try:
        if data.get("type") == "audio":
            fmt = data.get("format", "mp3")
            bitrate = str(data.get("bitrate", "320"))
            pp = {"key": "FFmpegExtractAudio", "preferredcodec": fmt}
            if fmt in ("mp3", "m4a", "opus", "ogg"):
                pp["preferredquality"] = bitrate
            opts = {**base, "format": "bestaudio/best", "postprocessors": [pp]}
        else:
            h = int(data.get("quality", 1080))
            cont = data.get("container", "mp4")
            # Best video at or under the chosen height + best audio, merged.
            fsel = f"bestvideo[height<={h}]+bestaudio/best[height<={h}]"
            opts = {**base, "format": fsel, "merge_output_format": cont}

        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])

        files = [f for f in glob.glob(os.path.join(tmp, "*")) if not f.endswith((".part", ".ytdl"))]
        if not files:
            raise RuntimeError("No output file produced")
        path = max(files, key=os.path.getsize)
        name = os.path.basename(path)
        # Read into memory so the temp folder can be deleted right away.
        with open(path, "rb") as f:
            payload = f.read()
        resp = Response(payload, mimetype="application/octet-stream")
        resp.headers["Content-Disposition"] = f"attachment; filename*=UTF-8''{quote(name)}"
        resp.headers["Access-Control-Expose-Headers"] = "Content-Disposition"
        return resp
    except Exception as e:
        return jsonify(error=str(e)), 400
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
