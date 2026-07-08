import os
import platform
import shutil
import subprocess
from dotenv import load_dotenv
from langchain_groq import ChatGroq
import whisper
import yt_dlp

load_dotenv()

# Only force a Windows-specific ffmpeg location if we're actually on Windows.
# On Linux/Render/Mac this used to silently break because C:\ffmpeg\bin
# doesn't exist there.
if platform.system() == "Windows" and os.path.exists(r"C:\ffmpeg\bin"):
    os.environ["PATH"] = r"C:\ffmpeg\bin" + os.pathsep + os.environ["PATH"]

# Load Groq model
# NOTE: mixtral-8x7b-32768 has been decommissioned by Groq.
# Check https://console.groq.com/docs/models for the current list if this
# model ever gets deprecated too.
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=os.getenv("GROQ_API_KEY")
)

def get_ffmpeg_path():
    """Get the correct ffmpeg path, cross-platform."""

    # 1. Check PATH first (works on Linux/Render, Mac, and Windows if
    #    ffmpeg was added to PATH properly)
    found = shutil.which("ffmpeg")
    if found:
        return found

    # 2. Windows-specific fallback locations
    if platform.system() == "Windows":
        possible_paths = [
            r"C:\ffmpeg\bin\ffmpeg.exe",
            r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
            r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
        ]
        for path in possible_paths:
            if os.path.exists(path):
                return path

    # 3. Last resort: ask the OS directly
    try:
        which_cmd = "where" if platform.system() == "Windows" else "which"
        result = subprocess.run([which_cmd, "ffmpeg"], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip().split('\n')[0]
    except Exception:
        pass

    return None

def summarize(text):
    """Summarize lecture text using Groq"""
    try:
        prompt = f"""Summarize this lecture into key bullet points with main takeaways:
        
        {text[:8000]}
        
        Summary:"""
        response = llm.invoke(prompt)
        return response.content
    except Exception as e:
        return f"Error summarizing: {str(e)}"

def transcribe_video(audio_path):
    """Transcribe audio/video using Whisper"""
    try:
        # Check if file exists
        if not os.path.exists(audio_path):
            return f"File not found: {audio_path}"
        
        model = whisper.load_model("base")
        result = model.transcribe(audio_path)
        return result["text"]
    except Exception as e:
        return f"Error transcribing: {str(e)}"

def download_youtube(url):
    """Download YouTube audio using yt-dlp"""
    try:
        ffmpeg_path = get_ffmpeg_path()
        if ffmpeg_path:
            print(f"✅ Found FFmpeg at: {ffmpeg_path}")
        
        output_template = "%(id)s_audio.%(ext)s"
        
        ydl_opts = {
            'format': 'bestaudio[ext=m4a]/bestaudio[ext=webm]/bestaudio/best',
            'outtmpl': output_template,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
            }],
            'postprocessor_args': {
                'FFmpegExtractAudio': ['-q:a', '0'],  # Best audio quality
            },
            'ffmpeg_location': ffmpeg_path if ffmpeg_path else None,
            'quiet': False,
            'no_warnings': False,
            'ignoreerrors': False,
            'extractor_retries': 3,
        }
        # YouTube increasingly blocks requests from servers/datacenters with
        # "Sign in to confirm you're not a bot". Passing cookies from a real,
        # logged-in browser session works around this. See README for how to
        # export a cookies.txt file.
        #
        # yt-dlp writes updated session cookies back to this file after use,
        # but on Render (and similar hosts) the Secret File is mounted
        # read-only at /etc/secrets/..., so we copy it to a writable temp
        # path first and point yt-dlp at the copy instead of the original.
        cookies_file = os.getenv("YOUTUBE_COOKIES_FILE")
        if cookies_file and os.path.exists(cookies_file):
            import shutil as _shutil
            import tempfile
            writable_cookies = os.path.join(tempfile.gettempdir(), "youtube_cookies_writable.txt")
            _shutil.copyfile(cookies_file, writable_cookies)
            ydl_opts['cookiefile'] = writable_cookies
            print(f"🍪 Using cookies file (writable copy): {writable_cookies}")
        else:
            print("⚠️ No YOUTUBE_COOKIES_FILE set — downloads may fail with "
                  "'Sign in to confirm you're not a bot' on hosted deployments.")

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        # Robust file detection
        import glob
        downloaded_files = glob.glob("*_audio.*")
        if downloaded_files:
            for f in downloaded_files:
                if f.endswith('.mp3'):
                    return f
            return downloaded_files[0]
        
        # Fallback
        for pattern in ["*_audio.mp3", "*_audio.webm", "*_audio.m4a"]:
            matches = glob.glob(pattern)
            if matches:
                return matches[0]
        
        return "Audio file not created"
            
    except Exception as e:
        return f"Error downloading: {str(e)}"         

def process_video(url=None, file_path=None):
    """Main function to process video and generate summary"""
    
    # Get audio
    if url:
        print("📥 Downloading audio from YouTube...")
        audio_file = download_youtube(url)
        if "Error" in audio_file or "not created" in audio_file:
            return audio_file
    elif file_path:
        audio_file = file_path
        # Check if file exists
        if not os.path.exists(audio_file):
            return f"File not found: {audio_file}"
    else:
        return "No video source provided"
    
    print(f"🎵 Found audio file: {audio_file}")
    
    # Transcribe
    print("🔄 Transcribing audio... (this may take a few minutes)")
    transcript = transcribe_video(audio_file)
    if "Error" in transcript:
        return transcript
    
    # Summarize
    print("📝 Generating summary...")
    summary = summarize(transcript)
    
    # Cleanup temp file
    if url and os.path.exists(audio_file):
        os.remove(audio_file)
    
    return summary

if __name__ == "__main__":
    print("🎯 Testing summarizer...")
    
    # Test FFmpeg
    ffmpeg = get_ffmpeg_path()
    if ffmpeg:
        print(f"✅ FFmpeg found at: {ffmpeg}")
    else:
        print("❌ FFmpeg not found!")
        print("Please make sure FFmpeg is installed at C:\\ffmpeg\\bin\\ffmpeg.exe")