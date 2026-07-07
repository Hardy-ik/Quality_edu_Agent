import os
import subprocess
from summarizer import process_video, get_ffmpeg_path

# Check FFmpeg
ffmpeg_path = get_ffmpeg_path()
if ffmpeg_path:
    print(f"✅ FFmpeg found at: {ffmpeg_path}")
else:
    print("❌ FFmpeg NOT found in PATH or common locations")
    print("Please add C:\\ffmpeg\\bin to your system PATH")
    exit()

# Test with a local video file
# Use any video file you have, or download one
video_file = "your_video.mp4"  # Change this to your file

if os.path.exists(video_file):
    print(f"\n🎬 Testing with local file: {video_file}")
    result = process_video(file_path=video_file)
    print("\n" + "="*50)
    print("📝 SUMMARY:")
    print("="*50)
    print(result)
else:
    print(f"\n⚠️ File '{video_file}' not found!")
    print("Current directory contents:")
    for f in os.listdir():
        print(f"  - {f}")
    
    # Try YouTube instead
    print("\n🎬 Testing YouTube download...")
    result = process_video(url="https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    print("\n" + "="*50)
    print("📝 SUMMARY:")
    print("="*50)
    print(result)