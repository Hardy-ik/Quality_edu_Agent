import streamlit as st
import os
from dotenv import load_dotenv
from summarizer import process_video

load_dotenv()

# Page config
st.set_page_config(
    page_title="📚 Lecture Summarizer AI",
    page_icon="📚",
    layout="wide"
)

# Check API Key
if not os.getenv("GROQ_API_KEY"):
    st.error("⚠️ GROQ_API_KEY not found! Please add it to .env file")
    st.stop()

# Header
st.title("📚 Lecture Summarizer AI Agent")
st.markdown("*Transform 2-hour lectures into 5-minute notes using AI*")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    st.markdown("**Language:** English + Hindi")
    st.markdown("**Model:** Groq openai/gpt-oss-20b")
    st.markdown("**Transcription:** Whisper (base)")
    st.markdown("**SDG Goal:** #4 Quality Education")
    st.markdown("---")
    st.markdown("### 📖 How to use:")
    st.markdown("1. Paste YouTube URL")
    st.markdown("2. Or upload video file")
    st.markdown("3. Click 'Summarize Now!'")
    st.markdown("4. Get instant notes!")

# Main area
st.subheader("📥 Input")

col1, col2 = st.columns([2, 1])

with col1:
    input_type = st.radio("Choose input type:", ["YouTube URL", "Upload Video"], horizontal=True)
    
    video_url = None
    uploaded_file = None
    
    if input_type == "YouTube URL":
        video_url = st.text_input(
            "Enter YouTube URL:", 
            placeholder="https://www.youtube.com/watch?v=...",
            help="Paste any lecture or educational video URL"
        )
    else:
        uploaded_file = st.file_uploader(
            "Upload video file:", 
            type=['mp4', 'mov', 'avi', 'mkv', 'mp3', 'wav'],
            help="Upload a lecture video or audio file"
        )

# Summarize Button
if st.button("🚀 Summarize Now!", type="primary", use_container_width=True):
    
    # Validation
    if not video_url and not uploaded_file:
        st.error("⚠️ Please provide a video URL or upload a file!")
        st.stop()
    
    # Process
    with st.spinner("🔄 Processing your lecture... This may take a minute..."):
        try:
            if video_url:
                summary = process_video(url=video_url)
            elif uploaded_file:
                # Save uploaded file
                with open("temp_video.mp4", "wb") as f:
                    f.write(uploaded_file.read())
                summary = process_video(file_path="temp_video.mp4")
                os.remove("temp_video.mp4")  # Clean up
            
            # Display result
            if "Error" in summary:
                st.error(f"❌ {summary}")
            else:
                st.success("✅ Summary generated successfully!")
                
                # Show summary in nice format
                st.markdown("---")
                st.subheader("📝 Summary Notes")
                st.markdown(summary)
                
                # Download button
                st.download_button(
                    label="📥 Download Summary (.txt)",
                    data=summary,
                    file_name="lecture_summary.txt",
                    mime="text/plain"
                )
                
        except Exception as e:
            st.error(f"❌ Unexpected error: {str(e)}")
            st.info("Please check your video URL or try again.")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <small>Built with ❤️ using Streamlit, Groq API & OpenAI Whisper</small><br>
    <small>SDG #4 - Quality Education</small>
</div>
""", unsafe_allow_html=True)