# 📚 Lecture Summarizer AI Agent

Transform long lecture videos into concise, 5-minute study notes using AI. Paste a YouTube link or upload a video/audio file, and get a bullet-point summary you can download.

Built for **SDG #4 — Quality Education**.

---

## ✨ Features

- 🎥 Accepts a YouTube URL **or** an uploaded video/audio file (`mp4`, `mov`, `avi`, `mkv`, `mp3`, `wav`)
- 📝 Transcribes audio locally using OpenAI's **Whisper** (`base` model)
- 🤖 Summarizes the transcript into key bullet points using **Groq** (`openai/gpt-oss-20b`)
- 📥 One-click download of the generated summary as a `.txt` file
- 🖥️ Simple web UI built with **Streamlit**

---

## 🧱 Tech Stack

| Layer          | Tool                          |
|----------------|--------------------------------|
| UI             | Streamlit                     |
| Transcription  | OpenAI Whisper (`base`)       |
| Summarization  | Groq API (`openai/gpt-oss-20b`) via LangChain |
| Video download | yt-dlp                        |
| Audio decoding | FFmpeg                        |

---

## 📋 Prerequisites

- Python 3.10+
- [FFmpeg](https://ffmpeg.org/download.html) installed and available on your system `PATH`
  - Windows: install to any location and add its `bin` folder to `PATH`, or place it at `C:\ffmpeg\bin`
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt-get install ffmpeg`
- A free [Groq API key](https://console.groq.com/keys)

---

## ⚙️ Setup

1. **Clone the repo**
   ```bash
   git clone https://github.com/Hardyik/Quality_edu_Agent.git
   cd Quality_edu_Agent
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your Groq API key**

   Create a `.env` file in the project root:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```

5. **(For hosted deployments) Add YouTube cookies**

   When this app runs on a server (Render, a VPS, etc.) instead of your own machine, YouTube will often block the download with:
   ```
   ERROR: [youtube] ...: Sign in to confirm you're not a bot.
   ```
   This happens because the request comes from a datacenter IP with no browser session behind it — it's not something in the app's code, it's YouTube's bot detection. The fix is to give yt-dlp cookies from a real, logged-in browser session:

   1. In a Chrome/Firefox browser where you're logged into YouTube, install a "cookies.txt" export extension (e.g. **Get cookies.txt LOCALLY**).
   2. Visit youtube.com, then use the extension to export cookies to a file, e.g. `youtube_cookies.txt`.
   3. Upload that file to your server (or commit it somewhere private — **never commit it to a public repo**, it contains session credentials).
   4. Set an environment variable pointing to it:
      ```
      YOUTUBE_COOKIES_FILE=/path/to/youtube_cookies.txt
      ```
   5. Restart the app.

   Cookies expire periodically (YouTube sessions aren't permanent), so if the bot-detection error comes back after a while, just re-export and re-upload a fresh cookies file.

   Running the app locally on your own laptop usually doesn't hit this error at all, since your home IP and browser look like a normal user to YouTube.

---

## ▶️ Running the app

Streamlit apps must be started with the `streamlit` CLI, **not** `python app.py`:

```bash
streamlit run app.py
```

This opens the app in your browser at `http://localhost:8501`.

---

## 📁 Project structure

```
Quality_edu_Agent/
├── app.py              # Streamlit UI
├── summarizer.py        # Core pipeline: download → transcribe → summarize
├── requirements.txt      # Pinned dependencies
└── .env                  # Your GROQ_API_KEY (not committed)
```

---

## 🚀 Deploying to Render

This repo includes a `Dockerfile` that installs FFmpeg and deno, and binds Streamlit to the port Render assigns at runtime.

1. Push `Dockerfile` and `.dockerignore` to your repo alongside the existing files.
2. In the Render dashboard: **New → Web Service** → connect this repo.
3. Render will detect the `Dockerfile` automatically — no build/start command needed, they're baked into the image.
4. Under **Environment**, add:
   - `GROQ_API_KEY` = your Groq key
   - `YOUTUBE_COOKIES_FILE` = `/etc/secrets/youtube_cookies.txt` (see next step)
5. Under **Secret Files**, add a file named `youtube_cookies.txt` (Render mounts secret files at `/etc/secrets/<filename>`) and paste in the contents of a cookies.txt exported from a logged-in YouTube session (see the cookies section above). Do **not** commit this file to the repo.
6. Deploy. First build will take a while — it's pulling PyTorch and Whisper.

**Sizing note:** Whisper (`base` model) plus PyTorch need more than Render's free-tier 512MB RAM typically allows. If you hit out-of-memory errors on deploy, either upgrade to a paid instance type or switch to a smaller model in `summarizer.py`:
```python
model = whisper.load_model("tiny")  # instead of "base"
```
`tiny` is faster and lighter but somewhat less accurate, especially on Hindi audio.

---

## 🩹 Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Endless `missing ScriptRunContext!` warnings, nothing renders | Ran `python app.py` instead of the Streamlit CLI | Use `streamlit run app.py` |
| `Error code: 400 ... model ... has been decommissioned` | Groq retired the pinned model | Check [console.groq.com/docs/models](https://console.groq.com/docs/models) for a currently supported model and update it in `summarizer.py` |
| `FFmpeg not found` / audio extraction fails | FFmpeg isn't installed or isn't on `PATH` | Install FFmpeg for your OS (see Prerequisites) and confirm `ffmpeg -version` works in your terminal |
| YouTube download warns about missing JS runtime | YouTube extraction increasingly needs a JS runtime | Install `deno` alongside FFmpeg if downloads start failing |
| `Sign in to confirm you're not a bot` on a deployed/hosted instance | YouTube blocks datacenter IPs without a browser session | Export cookies from a logged-in browser and set `YOUTUBE_COOKIES_FILE` (see Setup step 5) |
| `GROQ_API_KEY not found` error on startup | `.env` missing or key not set | Confirm `.env` exists in the project root with `GROQ_API_KEY=...` |

---

## 🗺️ Roadmap (from the business model canvas)

- WhatsApp-based delivery channel alongside the web app
- Hindi + English summary support
- Freemium pricing (₹99/month), premium tier (₹49/month), and college licensing (₹5000/year)

---

## 📄 License

Made by Hardik(Me). HEHHEHEE