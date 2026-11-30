# 🎬 NexConvo

> **Paste a YouTube link. Pick your quality. Download.**

NexConvo is a clean, fast web app for downloading YouTube **videos** (up to 4K) and **audio** (MP3, M4A, OPUS, OGG, FLAC, WAV), with a hand-drawn 2D sketch interface that works on desktop and phone.

🌐 **Live demo:** https://nex-convo.vercel.app/ (This Is Only A Live Demo)

---

## ✨ Features

- 🎥 **Video quality:** 4K (2160p), 1440p, 1080p, 720p, 480p, 360p, 240p
- 📦 **Video containers:** MP4, WEBM, MKV
- 🎵 **Audio formats:** MP3 (320 / 256 / 192 / 128 / 64 kbps), M4A (256 / 128 kbps), OPUS, OGG, FLAC (lossless), WAV
- 🔍 **Analyze first:** see the title, thumbnail, and length before downloading
- 📱 **Responsive:** works on phones, tablets, and PCs
- 🎨 **2D sketch design:** chunky outlined buttons and playful animations

---

## 🛠️ Tech Stack

| Part      | Technology                         |
|-----------|------------------------------------|
| Frontend  | HTML, CSS, vanilla JavaScript      |
| Backend   | Python, Flask, Flask-CORS          |
| Download  | yt-dlp                             |
| Converter | FFmpeg                             |
| Hosting   | Docker on Render                   |

---

## 🚀 Run Locally

**Requirements:** Python 3.11+ and FFmpeg installed and on your PATH.

```bash
# 1. Clone the repository
git clone https://github.com/nexxzex/NexConvo.git
cd NexConvo

# 2. Install Python packages
pip install -r requirements.txt

# 3. Start the server
python server.py
```

Then open **http://localhost:5000** in your browser.

**On your phone (same Wi-Fi):** open `http://YOUR-PC-IP:5000`, for example `http://192.168.1.5:5000`. Find your IP with `ipconfig` on Windows.

---

## ☁️ Deploy on Render

1. Push this repo to GitHub.
2. On [Render](https://render.com), click **New + → Web Service**.
3. Connect the repo and choose **Docker** as the runtime.
4. Pick the **Free** instance and click **Deploy**.

The included `Dockerfile` installs Python and FFmpeg automatically.

---

## 📁 Project Structure

```
NexConvo/
├── index.html        # Website (UI, styles, scripts)
├── server.py         # Flask backend (info + download API)
├── requirements.txt  # Python dependencies
├── Dockerfile        # Container setup with FFmpeg
└── README.md         # This file
```

---

## ⚠️ Disclaimer

NexConvo is provided for **personal and educational use only**. Downloading YouTube content may violate YouTube's Terms of Service and copyright law. Only download videos you own or have permission to use. The creator is not responsible for how this tool is used.

---

## 🙌 Contributing

Ideas and pull requests are welcome. Open an issue to discuss a change first.

---

## 🔗 Connect

- 📸 Instagram: [@nexx.codes](https://instagram.com/nexx.codes)
- 💻 GitHub: [@nexxzex](https://github.com/nexxzex)

---

<p align="center">Made with 💜 by <b>nexxzex</b></p>
