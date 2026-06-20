"""
VoicePrism - Phase 8 (The Golden Demo Dashboard)
A Streamlit frontend with Live Microphone Recording connecting to FastAPI.

Run: streamlit run phase8_dashboard.py
"""

import streamlit as st
import requests
import time
from audiorecorder import audiorecorder

# Configure the page
st.set_page_config(page_title="VoicePrism Core", page_icon="🎙️", layout="wide")

# API Configuration
API_URL = "http://localhost:8000/api/process_conversation"
AUDIO_BASE_URL = "http://localhost:8000"

def process_and_render(files_payload):
    """Handles sending the audio to the API and rendering the visual dashboard."""
    start_time = time.time()
    try:
        response = requests.post(API_URL, files=files_payload)
        process_time = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            st.success(f"Pipeline Execution Complete in {process_time:.2f} seconds.")
            
            # --- TELEMETRY DASHBOARD ---
            st.subheader("📊 System Telemetry")
            col1, col2, col3 = st.columns(3)
            col1.metric("Sample Rate", data["telemetry"]["sample_rate"])
            col2.metric("Sources Detected", data["telemetry"]["sources_detected"])
            col3.metric("Pipeline Status", data["status"].upper())
            
            st.divider()
            
            # --- CONVERSATIONAL MATRIX ---
            st.subheader("💬 Diarized Cognitive Logs")
            
            for idx, result in enumerate(data.get("results", [])):
                with st.expander(f"Entity Detected: {result['speaker']} (Confidence: {result['confidence']})", expanded=True):
                    c1, c2 = st.columns([2, 1])
                    with c1:
                        st.markdown(f"**🗣️ Transcript:** \n> {result['transcript']}")
                        st.markdown(f"**🧠 Intent Vector:** `{result['intent']}`")
                        st.markdown(f"**⚡ Action Trigger:** `{result['action']}`")
                        st.markdown(f"**🤖 AI Response:** \n> {result['ai_response']}")
                        
                    with c2:
                        st.markdown("**Synthesized Audio Response:**")
                        audio_url = f"{AUDIO_BASE_URL}{result['tts_audio_url']}"
                        st.audio(audio_url, format="audio/wav")
        else:
            st.error(f"API Error: {response.status_code}")
            st.json(response.json())
            
    except requests.exceptions.ConnectionError:
        st.error("🚨 CRITICAL ERROR: Could not connect to the FastAPI server. Ensure `python main.py` is running.")

# --- MAIN DASHBOARD UI ---
st.title("🎙️ VoicePrism: Matrix Breakers Core")
st.markdown("Zero-Shot Audio Separation, Biometric Identity, and Cognitive Transcription.")

st.sidebar.header("Control Panel")

# --- OPTION 1: LIVE MICROPHONE INPUT ---
st.sidebar.subheader("🔴 Live Audio Input")
audio = audiorecorder("🎤 Click to Record", "🛑 Click to Stop")

if len(audio) > 0:
    # Match the 16kHz mono pipeline requirements
    audio.frame_rate = 16000
    audio.channels = 1
    
    # Save the live recording to a buffer file
    audio.export("live_recording.wav", format="wav")
    st.sidebar.audio("live_recording.wav")
    
    # Send the live recording to the pipeline
    if st.sidebar.button("Process Live Audio", type="primary", use_container_width=True):
        with st.spinner("Transmitting Live Audio to VoicePrism Core..."):
            with open("live_recording.wav", "rb") as f:
                files = {"audio_file": ("live_recording.wav", f, "audio/wav")}
                process_and_render(files)

st.sidebar.divider()

# --- OPTION 2: FILE UPLOAD (FALLBACK) ---
st.sidebar.subheader("📁 Upload Audio (Fallback)")
st.sidebar.info("Upload a 16kHz Mono .wav file.")
uploaded_file = st.sidebar.file_uploader("Upload Audio Stream", type=["wav"])

if uploaded_file is not None:
    st.sidebar.audio(uploaded_file, format="audio/wav")
    
    if st.sidebar.button("Process Uploaded Audio", type="secondary", use_container_width=True):
        with st.spinner("Transmitting Upload to VoicePrism Core..."):
            files = {"audio_file": (uploaded_file.name, uploaded_file.getvalue(), "audio/wav")}
            process_and_render(files)
