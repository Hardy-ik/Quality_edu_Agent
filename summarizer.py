import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
import whisper
import yt_dlp

load_dotenv()

# Load Groq model
llm = ChatGroq(
    model="mixtral-8x7b-32768",
    api_key=os.getenv("GROQ_API_KEY")
)

def summarize(text):
    """Summarize lecture text using Groq"""
    prompt = f"Summarize this lecture into key bullet points:\n\n{text}"
    response = llm.invoke(prompt)
    return response.content

def transcribe_video(video_path):
    """Extract audio and transcribe using Whisper"""
    model = whisper.load_model("base")
    result = model.transcribe(video_path)
    return result["text"]

def download_youtube(url):
    """Download YouTube video audio"""
    ydl_opts = {'format': 'bestaudio/best', 'quiet': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return info['url']  # Return audio URL