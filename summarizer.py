import os
import subprocess
from dotenv import load_dotenv
from langchain_groq import ChatGroq
import whisper
import yt_dlp
import os
os.environ["PATH"] = r"C:\ffmpeg\bin" + os.pathsep + os.environ["PATH"]
load_dotenv()

# Load Groq model
llm = ChatGroq(
    model="mixtral-8x7b-32768",
    api_key=os.getenv("GROQ_API_KEY")
)

def get_ffmpeg_path():
    """Get the correct ffmpeg path"""
    # Common paths where ffmpeg might be installed
    possible_paths = [
        r"C:\ffmpeg\bin\ffmpeg.exe",
        r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
        r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    # Try to find in PATH
    try:
        result = subprocess.run(['where', 'ffmpeg'], capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout.strip().split('\n')[0]
    except:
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
        # Get ffmpeg path
        ffmpeg_path = get_ffmpeg_path()
        if ffmpeg_path:
            print(f"✅ Found FFmpeg at: {ffmpeg_path}")
        
        # Set output template
        output_template = "audio"
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': output_template,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
            }],
            'ffmpeg_location': ffmpeg_path if ffmpeg_path else None,  # Explicitly tell yt-dlp where ffmpeg is
            'quiet': False,
            'no_warnings': False
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        # Check for the file
        possible_files = ["audio.mp3", "audio.webm", "audio.m4a"]
        for filename in possible_files:
            if os.path.exists(filename):
                return filename
        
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