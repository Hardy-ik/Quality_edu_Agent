from summarizer import process_video

# Test with a YouTube video
# Replace with any educational video URL
url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

print("🎬 Testing YouTube download...")
result = process_video(url=url)
print("\n" + "="*50)
print("RESULT:")
print("="*50)
print(result)