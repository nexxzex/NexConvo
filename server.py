"""
NexConvo backend.

Local:   python server.py        -> http://localhost:5000
Hosted:  Render sets the PORT environment variable automatically.
"""
import os
import shutil
import tempfile
import glob
from urllib.parse import quote

from flask import Flask, request, jsonify, Response, send_from_directory
from flask_cors import CORS
import yt_dlp

HERE = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
CORS(app)


@app.get("/")
def home():
    # Serves the website itself, so you can open the server address in a browser or phone.
    return send_from_directory(HERE, "index.html")


@app.get("/manifest.json")
def manifest():
    return send_from_directory(HERE, "manifest.json", mimetype="application/manifest+json")


@app.get("/sw.js")
def service_worker():
    return send_from_directory(HERE, "sw.js", mimetype="application/javascript")


@app.get("/icon.svg")
def icon():
    return send_from_directory(HERE, "icon.svg", mimetype="image/svg+xml")


def fmt_duration(seconds):
    s = int(seconds or 0)
    h, m, sec = s // 3600, (s % 3600) // 60, s % 60
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"


@app.get("/api/playlist")
def playlist():
    url = request.args.get("url", "").strip()
    if not url:
        return jsonify(error="No URL given"), 400
    try:
        # extract_flat: list the videos without downloading each one's details
        opts = {"quiet": True, "skip_download": True, "extract_flat": "in_playlist"}
        with yt_dlp.YoutubeDL(opts) as ydl:
            d = ydl.extract_info(url, download=False)
        items = []
        for i, e in enumerate(d.get("entries") or [], start=1):
            if not e:
                continue
            vid = e.get("id")
            items.append({
                "index": i,
                "title": e.get("title") or f"Video {i}",
                "url": e.get("url") if str(e.get("url", "")).startswith("http")
                       else f"https://www.youtube.com/watch?v={vid}",
                "duration_str": fmt_duration(e.get("duration")),
            })
        return jsonify(title=d.get("title") or "Playlist", items=items)
    except Exception as e:
        return jsonify(error=str(e)), 400


@app.get("/api/info")
def info():
    url = request.args.get("url", "").strip()
    if not url:
        return jsonify(error="No URL given"), 400
    try:
        with yt_dlp.YoutubeDL({"quiet": True, "skip_download": True, "noplaylist": True}) as ydl:
            d = ydl.extract_info(url, download=False)
        return jsonify(
            title=d.get("title"),
            thumbnail=d.get("thumbnail"),
            duration_str=fmt_duration(d.get("duration")),
        )
    except Exception as e:
        return jsonify(error=str(e)), 400


@app.post("/api/download")
def download():
    data = request.get_json(force=True)
    url = (data.get("url") or "").strip()
    if not url:
        return jsonify(error="No URL given"), 400

    tmp = tempfile.mkdtemp(prefix="nexconvo_")
    try:
        out = os.path.join(tmp, "%(title).150B.%(ext)s")
        base = {"outtmpl": out, "quiet": True, "noplaylist": True}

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
            fsel = f"bestvideo[height<={h}]+bestaudio/best[height<={h}]"
            opts = {**base, "format": fsel, "merge_output_format": cont}

        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])

        files = [f for f in glob.glob(os.path.join(tmp, "*"))
                 if not f.endswith((".part", ".ytdl"))]
        if not files:
            raise RuntimeError("No output file was produced")

        path = max(files, key=os.path.getsize)
        name = os.path.basename(path)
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
