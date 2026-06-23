"""
VoicePrism - Phase 8 (Samsung Hackathon Demo Dashboard)
Premium Streamlit frontend — Live Record | Dummy Files | Upload
"""

import os
import glob
import streamlit as st
import requests
import time
from audiorecorder import audiorecorder

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="VoicePrism | Matrix Breakers",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# PREMIUM CSS
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"], .main {
    font-family: 'Inter', sans-serif !important;
    background-color: #080c14 !important;
    color: #e2e8f0 !important;
}
#MainMenu, footer, header {visibility: hidden;}
.block-container { padding: 1.2rem 2rem 2rem 2rem !important; max-width: 100% !important; }

/* ---- Hero ---- */
.hero-banner {
    background: linear-gradient(135deg, #0f172a 0%, #111827 40%, #0a0f1e 100%);
    border: 1px solid rgba(99,102,241,0.25);
    border-radius: 18px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    position: relative; overflow: hidden;
}
.hero-banner::before {
    content: ''; position: absolute; top: -40%; left: -5%; width: 40%; height: 200%;
    background: radial-gradient(ellipse, rgba(99,102,241,0.13) 0%, transparent 65%);
    pointer-events: none;
}
.hero-banner::after {
    content: ''; position: absolute; top: -40%; right: -5%; width: 40%; height: 200%;
    background: radial-gradient(ellipse, rgba(14,165,233,0.09) 0%, transparent 65%);
    pointer-events: none;
}
.hero-title {
    font-size: 2.4rem; font-weight: 800;
    background: linear-gradient(90deg, #818cf8, #38bdf8, #a78bfa);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin: 0.5rem 0 0.3rem 0; letter-spacing: -0.5px;
}
.hero-subtitle { font-size: 0.9rem; color: #64748b; }
.badge {
    display: inline-block;
    background: rgba(99,102,241,0.15); border: 1px solid rgba(99,102,241,0.35);
    color: #818cf8; font-size: 0.65rem; font-weight: 600;
    padding: 2px 9px; border-radius: 20px; margin-right: 5px;
    letter-spacing: 0.8px; text-transform: uppercase;
}

/* ---- Sidebar ---- */
[data-testid="stSidebar"] {
    background: #0c1220 !important;
    border-right: 1px solid rgba(99,102,241,0.12) !important;
}
[data-testid="stSidebar"] .block-container { padding: 1rem 1rem !important; }
.sidebar-logo {
    text-align: center; padding: 0 0 1rem 0;
    font-size: 0.72rem; font-weight: 700; letter-spacing: 2.5px;
    text-transform: uppercase; color: #334155;
}

/* ---- Input mode pills ---- */
.stRadio > div { gap: 0.4rem !important; }
.stRadio > div > label {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 8px !important;
    padding: 0.45rem 0.75rem !important;
    font-size: 0.82rem !important;
    color: #94a3b8 !important;
    cursor: pointer !important;
    transition: all 0.2s !important;
}
.stRadio > div > label:hover { border-color: rgba(99,102,241,0.4) !important; color: #c7d2fe !important; }

/* ---- Input panel box ---- */
.input-panel {
    background: linear-gradient(135deg, #0c1220, #0f172a);
    border: 1px solid rgba(99,102,241,0.18);
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.5rem;
}
.panel-title {
    font-size: 0.68rem; font-weight: 700; letter-spacing: 1.8px;
    text-transform: uppercase; color: #475569; margin-bottom: 1rem;
}

/* ---- Divider ---- */
.section-divider {
    font-size: 0.68rem; font-weight: 700; letter-spacing: 1.8px;
    text-transform: uppercase; color: #334155;
    border-bottom: 1px solid rgba(255,255,255,0.05);
    padding-bottom: 0.5rem; margin: 1.2rem 0 1rem 0;
}

/* ---- Metric cards ---- */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #0f172a, #111827) !important;
    border: 1px solid rgba(99,102,241,0.18) !important;
    border-radius: 12px !important;
    padding: 1rem 1.2rem !important;
    position: relative; overflow: hidden;
}
[data-testid="stMetricValue"] { color: #e2e8f0 !important; font-size: 1.4rem !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: #475569 !important; font-size: 0.7rem !important; letter-spacing: 1px !important; text-transform: uppercase !important; }

/* ---- Speaker result cards ---- */
.result-card {
    background: linear-gradient(135deg, #0c1220 0%, #0f172a 100%);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 16px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
    position: relative; overflow: hidden;
}
.result-card:hover { border-color: rgba(99,102,241,0.4); }
.result-card-accent {
    position: absolute; top: 0; left: 0;
    width: 4px; height: 100%;
    background: linear-gradient(180deg, #6366f1, #38bdf8);
    border-radius: 4px 0 0 4px;
}
.result-card-accent-2 {
    position: absolute; top: 0; left: 0;
    width: 4px; height: 100%;
    background: linear-gradient(180deg, #a78bfa, #ec4899);
    border-radius: 4px 0 0 4px;
}
.speaker-row { display: flex; align-items: center; gap: 0.7rem; margin-bottom: 1rem; }
.speaker-avatar {
    width: 40px; height: 40px;
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    border-radius: 10px; display: flex; align-items: center;
    justify-content: center; font-size: 1.1rem; flex-shrink: 0;
}
.speaker-avatar-2 {
    width: 40px; height: 40px;
    background: linear-gradient(135deg, #7c3aed, #db2777);
    border-radius: 10px; display: flex; align-items: center;
    justify-content: center; font-size: 1.1rem; flex-shrink: 0;
}
.speaker-name { font-size: 0.95rem; font-weight: 700; color: #e2e8f0; }
.speaker-conf { font-size: 0.7rem; color: #475569; font-family: 'JetBrains Mono', monospace; }
.info-row { display: flex; gap: 0.8rem; margin-bottom: 0.6rem; align-items: flex-start; }
.info-label {
    font-size: 0.65rem; font-weight: 700; letter-spacing: 1.2px;
    text-transform: uppercase; color: #334155; min-width: 75px; padding-top: 3px; flex-shrink: 0;
}
.info-value { font-size: 0.88rem; color: #94a3b8; line-height: 1.5; }
.tag-intent {
    display: inline-block;
    background: rgba(14,165,233,0.1); border: 1px solid rgba(14,165,233,0.25);
    color: #38bdf8; font-size: 0.7rem; font-weight: 600;
    padding: 2px 10px; border-radius: 20px; font-family: 'JetBrains Mono', monospace;
}
.tag-action {
    display: inline-block;
    background: rgba(167,139,250,0.1); border: 1px solid rgba(167,139,250,0.25);
    color: #a78bfa; font-size: 0.7rem; font-weight: 600;
    padding: 2px 10px; border-radius: 20px; font-family: 'JetBrains Mono', monospace;
}
.ai-bubble {
    background: rgba(99,102,241,0.07);
    border-left: 3px solid rgba(99,102,241,0.4);
    border-radius: 0 8px 8px 0;
    padding: 0.65rem 1rem; margin-top: 0.5rem;
    font-size: 0.9rem; color: #c7d2fe; line-height: 1.6; font-style: italic;
}

/* ---- Status banners ---- */
.banner-success {
    background: rgba(16,185,129,0.08); border: 1px solid rgba(16,185,129,0.22);
    border-radius: 10px; padding: 0.75rem 1.2rem; color: #34d399;
    font-weight: 600; margin-bottom: 1.2rem; font-size: 0.88rem;
}
.banner-error {
    background: rgba(239,68,68,0.08); border: 1px solid rgba(239,68,68,0.22);
    border-radius: 10px; padding: 0.75rem 1.2rem; color: #f87171;
    font-weight: 600; margin-bottom: 1.2rem; font-size: 0.88rem;
}

/* ---- Buttons ---- */
.stButton > button {
    background: linear-gradient(135deg, #4f46e5, #6366f1) !important;
    border: none !important; border-radius: 10px !important;
    color: white !important; font-weight: 600 !important;
    font-size: 0.875rem !important; padding: 0.55rem 1.4rem !important;
    box-shadow: 0 4px 15px rgba(99,102,241,0.3) !important;
    transition: all 0.2s ease !important; width: 100% !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(99,102,241,0.45) !important;
}

/* ---- Selectbox ---- */
[data-testid="stSelectbox"] > div > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 8px !important;
}

/* ---- Spinner ---- */
.stSpinner { color: #6366f1 !important; }

/* ---- Audio player ---- */
audio { width: 100% !important; filter: invert(0.9) hue-rotate(200deg); border-radius: 8px; margin-top: 0.5rem; }
</style>
""", unsafe_allow_html=True)

# ============================================================
# SESSION STATE INIT
# ============================================================
if "pipeline_result" not in st.session_state:
    st.session_state.pipeline_result = None
if "processing" not in st.session_state:
    st.session_state.processing = False
if "audio_label" not in st.session_state:
    st.session_state.audio_label = ""

# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown('<div class="sidebar-logo">⬡ VOICEPRISM CORE</div>', unsafe_allow_html=True)

    st.markdown("**⚙️ Connection**")
    local_api_port = st.text_input("Local API Port", value="8000",
                                   help="Change to 9002 if using SSH port forwarding")
    AUDIO_BASE_URL = f"http://localhost:{local_api_port}"
    API_URL = f"http://localhost:8000/api/process_conversation"
    st.caption(f"→ API: `localhost:8000` | Audio: `localhost:{local_api_port}`")

    st.markdown("---")
    st.markdown("**🎛️ Input Mode**")
    input_mode = st.radio(
        "input_mode",
        ["🎤 Live Record", "📂 Dummy Test Files", "📁 Upload File"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("**📖 Pipeline Stages**")
    st.markdown("""
<div style='font-size:0.75rem; color:#475569; line-height:2'>
① High-pass Filter (80Hz)<br>
② Stationary Noise Reduction<br>
③ Conv-TasNet Separation<br>
④ ECAPA-TDNN Biometrics<br>
⑤ Whisper ASR (tiny.en)<br>
⑥ TinyLlama Intent Router<br>
⑦ Silero Neural TTS
</div>
""", unsafe_allow_html=True)
    st.markdown("---")
    st.caption("Samsung Innovation Challenge 2026")
    st.caption("**Team: Matrix Breakers**")

# ============================================================
# HERO HEADER
# ============================================================
st.markdown("""
<div class="hero-banner">
    <div>
        <span class="badge">Samsung AI</span>
        <span class="badge">Active Noise Cancellation</span>
        <span class="badge">On-Device · Air-Gapped</span>
    </div>
    <div class="hero-title">🎙️ VoicePrism</div>
    <div class="hero-subtitle">Zero-Shot Source Separation · Biometric Speaker Identity · Command Transcription · Local LLM Response</div>
</div>
""", unsafe_allow_html=True)

# ============================================================
# PROCESSING FUNCTION
# ============================================================
def run_pipeline(files_payload, label):
    """Call the FastAPI backend and store result in session state."""
    try:
        start = time.time()
        resp = requests.post(API_URL, files=files_payload, timeout=300)
        elapsed = time.time() - start
        if resp.status_code == 200:
            data = resp.json()
            data["_elapsed"] = elapsed
            data["_label"] = label
            st.session_state.pipeline_result = data
        else:
            st.session_state.pipeline_result = {"_error": f"API Error {resp.status_code}: {resp.text}"}
    except requests.exceptions.ConnectionError:
        st.session_state.pipeline_result = {
            "_error": "🚨 Cannot connect to FastAPI on port 8000. Make sure `./run_voiceprism.sh` is running."
        }
    except requests.exceptions.Timeout:
        st.session_state.pipeline_result = {
            "_error": "⏱️ Request timed out. Models may still be loading — try again in 20 seconds."
        }

# ============================================================
# INPUT SECTION (always full width)
# ============================================================
with st.container():
    st.markdown('<div class="section-divider">Audio Input</div>', unsafe_allow_html=True)

    # ---------- MODE 1: LIVE RECORD ----------
    if input_mode == "🎤 Live Record":
        st.markdown('<div class="input-panel"><div class="panel-title">🎤 Live Microphone</div>', unsafe_allow_html=True)
        st.info("Record your audio, then click **Run Pipeline** below.")
        audio = audiorecorder("🔴 Start Recording", "⏹ Stop Recording")
        do_process = False
        if len(audio) > 0:
            audio.frame_rate = 16000
            audio.channels = 1
            audio.export("live_recording.wav", format="wav")
            st.audio("live_recording.wav")
            do_process = st.button("▶ Run Pipeline on Live Recording")
            if do_process:
                with open("live_recording.wav", "rb") as f:
                    run_pipeline({"audio_file": ("live_recording.wav", f.read(), "audio/wav")}, "Live Recording")
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # ---------- MODE 2: DUMMY FILES ----------
    elif input_mode == "📂 Dummy Test Files":
        st.markdown('<div class="input-panel"><div class="panel-title">📂 Dummy Test Files</div>', unsafe_allow_html=True)
        dummy_dir = os.path.join(os.path.dirname(__file__), "dummy_sounds")
        wav_files = sorted(glob.glob(os.path.join(dummy_dir, "*.wav")))

        if not wav_files:
            st.warning("No dummy files found. Run `python generate_dummy_sounds.py` on the remote machine.")
        else:
            descriptions = {
                "1_perfectly_audible.wav":  "1️⃣  Perfectly Audible — Clean command, no noise",
                "2_noisy_command.wav":       "2️⃣  Noisy Command — 50Hz hum + light static (SNR +10dB)",
                "3_negligible_voice.wav":    "3️⃣  Negligible Voice — Buried under heavy noise (SNR -5dB)",
                "4_overlapping_voices.wav":  "4️⃣  Overlapping Voices — Command + Background TV (SNR +3dB) ← Best demo",
            }
            choices = [(descriptions.get(os.path.basename(f), os.path.basename(f)), f) for f in wav_files]
            selected = st.selectbox("Select test file:", choices, format_func=lambda x: x[0])
            selected_label, selected_path = selected

            col_prev, col_btn = st.columns([3, 1])
            with col_prev:
                st.audio(selected_path, format="audio/wav")
            with col_btn:
                st.markdown("<br>", unsafe_allow_html=True)

            # Button OUTSIDE columns so result renders full-width
            if st.button("▶ Run Pipeline on Selected File"):
                fname = os.path.basename(selected_path)
                with open(selected_path, "rb") as f:
                    run_pipeline({"audio_file": (fname, f.read(), "audio/wav")}, fname)
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # ---------- MODE 3: UPLOAD ----------
    elif input_mode == "📁 Upload File":
        st.markdown('<div class="input-panel"><div class="panel-title">📁 Upload Custom Audio</div>', unsafe_allow_html=True)
        st.info("Upload any `.wav` file — ideally a 16kHz mono mix of voices or noisy speech.")
        uploaded = st.file_uploader("Drop WAV file", type=["wav"], label_visibility="collapsed")
        if uploaded:
            col_prev, col_btn = st.columns([3, 1])
            with col_prev:
                st.audio(uploaded, format="audio/wav")
            with col_btn:
                st.markdown("<br>", unsafe_allow_html=True)

            # Button OUTSIDE columns so result renders full-width
            if st.button("▶ Run Pipeline on Upload"):
                run_pipeline({"audio_file": (uploaded.name, uploaded.getvalue(), "audio/wav")}, uploaded.name)
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# ============================================================
# RESULTS SECTION — always full-width, outside any column
# ============================================================
if st.session_state.pipeline_result is not None:
    data = st.session_state.pipeline_result

    # Error state
    if "_error" in data:
        st.markdown(f'<div class="banner-error">{data["_error"]}</div>', unsafe_allow_html=True)

    else:
        elapsed = data.get("_elapsed", 0)
        label = data.get("_label", "Audio")

        st.markdown(
            f'<div class="banner-success">✅ Pipeline complete — <b>{label}</b> processed in <b>{elapsed:.1f}s</b></div>',
            unsafe_allow_html=True
        )

        # ---- Telemetry ----
        st.markdown('<div class="section-divider">System Telemetry</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        c1.metric("Sample Rate", data["telemetry"]["sample_rate"])
        c2.metric("Sources Separated", data["telemetry"]["sources_detected"])
        c3.metric("Pipeline Status", data["status"].upper())

        # ---- Speaker Results ----
        st.markdown('<div class="section-divider">Diarized Speaker Analysis</div>', unsafe_allow_html=True)

        accents = ["result-card-accent", "result-card-accent-2"]
        avatars = ["speaker-avatar", "speaker-avatar-2"]
        icons = ["🎙️", "🔊"]

        for idx, result in enumerate(data.get("results", [])):
            accent = accents[idx % 2]
            avatar = avatars[idx % 2]
            icon = icons[idx % 2]

            speaker  = result.get("speaker", f"Speaker {idx+1}")
            conf     = result.get("confidence", "N/A")
            transcript = result.get("transcript", "")
            intent   = result.get("intent", "—")
            action   = result.get("action", "—")
            ai_resp  = result.get("ai_response", "")
            tts_url  = result.get("tts_audio_url", "")

            st.markdown(f"""
<div class="result-card">
  <div class="{accent}"></div>
  <div class="speaker-row">
    <div class="{avatar}">{icon}</div>
    <div>
      <div class="speaker-name">Speaker {idx+1} — {speaker}</div>
      <div class="speaker-conf">Biometric Confidence: {conf}</div>
    </div>
  </div>
  <div class="info-row">
    <span class="info-label">🗣 Heard</span>
    <span class="info-value">{transcript}</span>
  </div>
  <div class="info-row">
    <span class="info-label">🧠 Intent</span>
    <span class="info-value"><span class="tag-intent">{intent}</span></span>
  </div>
  <div class="info-row">
    <span class="info-label">⚡ Action</span>
    <span class="info-value"><span class="tag-action">{action}</span></span>
  </div>
  <div class="info-row" style="flex-direction:column;gap:0.3rem;">
    <span class="info-label">🤖 AI Response</span>
    <div class="ai-bubble">{ai_resp}</div>
  </div>
</div>
""", unsafe_allow_html=True)

            if tts_url:
                st.audio(f"{AUDIO_BASE_URL}{tts_url}", format="audio/wav")

        # Clear button
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🗑 Clear Results"):
            st.session_state.pipeline_result = None
            st.rerun()
