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
        model = whisper.load_model("base")
        result = model.transcribe(audio_path)
        return result["text"]
    except Exception as e:
        return f"Error transcribing: {str(e)}"

def download_youtube(url, output="audio.mp3"):
    """Download YouTube audio to a file"""
    try:
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': output.replace('.mp3', ''),  # yt-dlp adds extension
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
            }],
            'quiet': True,
            'no_warnings': True
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        return output
    except Exception as e:
        return f"Error downloading: {str(e)}"

def process_video(url=None, file_path=None):
    """Main function to process video and generate summary"""
    
    # Get audio
    if url:
        audio_file = download_youtube(url)
        if "Error" in audio_file:
            return audio_file
    elif file_path:
        audio_file = file_path
    else:
        return "No video source provided"
    
    # Transcribe
    transcript = transcribe_video(audio_file)
    if "Error" in transcript:
        return transcript
    
    # Summarize
    summary = summarize(transcript)
    
    # Cleanup temp file
    if url and os.path.exists("audio.mp3"):
        os.remove("audio.mp3")
    
    return summary

# Test function
if __name__ == "__main__":
    # Test with a real YouTube lecture
    test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Replace with lecture
    print("🎯 Testing summarizer...")
    # result = process_video(url=test_url)
    # print(result)
    print("✅ Summarizer ready! Use process_video(url='...') to test.")