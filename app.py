import streamlit as st
from summarizer import summarize, transcribe_video, download_youtube

st.title("📚 Lecture Summarizer")
st.write("Paste YouTube link or upload video")

# Input
url = st.text_input("YouTube URL")
uploaded = st.file_uploader("Or upload video", type=['mp4', 'mov', 'avi'])

if st.button("Summarize"):
    with st.spinner("Processing..."):
        if url:
            # YouTube video
            audio_url = download_youtube(url)
            transcript = transcribe_video(audio_url)
        elif uploaded:
            # Local video
            transcript = transcribe_video(uploaded)
        
        # Generate summary
        summary = summarize(transcript)
        st.success("Summary ready!")
        st.write(summary)