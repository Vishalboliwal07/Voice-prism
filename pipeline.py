import os
import json
import uuid
import pickle
import torch
import soundfile as sf
import numpy as np
import scipy.signal as sp_signal
import noisereduce as nr
import ollama
import librosa

from asteroid.models import ConvTasNet
from speechbrain.inference.speaker import SpeakerRecognition
from faster_whisper import WhisperModel
from scipy.spatial.distance import cosine

# --- PyTorch 2.6+ compatibility fix ---
_orig_load = torch.load
def _safe_load(*a, **kw):
    kw.setdefault("weights_only", False)
    return _orig_load(*a, **kw)
torch.load = _safe_load
# --------------------------------------

class VoicePrismPipeline:
    def __init__(self):
        print("\n[INIT] Booting VoicePrism Deep-Tech Core... (This takes a few seconds)")
        self.output_dir = "api_outputs"
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 1. Load Separation Model
        print(" -> Loading Conv-TasNet...")
        self.tasnet = ConvTasNet.from_pretrained("JorisCos/ConvTasNet_Libri2Mix_sepclean_16k")
        self.tasnet.eval()
        
        # 2. Load Identity Model
        print(" -> Loading ECAPA-TDNN...")
        self.ecapa = SpeakerRecognition.from_hparams(
            source="speechbrain/spkrec-ecapa-voxceleb", 
            savedir="pretrained_models/spkrec-ecapa-voxceleb"
        )
        self.ecapa.eval()
        
        # 3. Load Transcription Model
        print(" -> Loading faster-whisper (base.en)...")
        self.whisper = WhisperModel("base.en", device="cpu", compute_type="float32")
        
        # 4. Load Database
        print(" -> Loading Biometric Database...")
        db_path = "speaker_db.pkl"
        if os.path.exists(db_path):
            with open(db_path, "rb") as f:
                self.speaker_db = pickle.load(f)
        else:
            self.speaker_db = {}
            print("  [WARN] speaker_db.pkl not found! Identities will not match.")
            
        # 5. Connect Local LLM (Ollama)
        print(" -> Connecting to Local Cognitive Engine (Ollama: Phi-3)...")
        
        # 6. Load Local TTS (Silero)
        print(" -> Loading Local Neural TTS (Silero)...")
        self.tts_model, _ = torch.hub.load(
            repo_or_dir='snakers4/silero-models',
            model='silero_tts',
            language='en',
            speaker='v3_en',
            trust_repo=True
        )
        # Note: self.tts_model.eval() is intentionally omitted to prevent AttributeError
            
        print("[INIT] Core is online and fully air-gapped.\n")

    async def process_audio(self, file_path):
        """Runs the entire 6-phase pipeline completely on-device."""
        print(" [Core] Phase 1 & 2: Ingesting & DSP Cleaning...")
        
        # librosa automatically converts to mono and forces the sample rate to exactly 16000Hz!
        mix, sr = librosa.load(file_path, sr=16000)
            
        nyq = sr / 2.0
        b, a = sp_signal.butter(4, 80.0 / nyq, btype="high")
        hp = sp_signal.filtfilt(b, a, mix).astype(np.float32)
        cleaned = nr.reduce_noise(y=hp, sr=sr, stationary=True, prop_decrease=0.6).astype(np.float32)
        
        print(" [Core] Phase 3: Conv-TasNet Separation (This takes time)...")
        with torch.no_grad():
            t_raw = torch.tensor(mix, dtype=torch.float32).unsqueeze(0)
            est_raw = self.tasnet(t_raw).squeeze(0).numpy()
            
            t_dsp = torch.tensor(cleaned, dtype=torch.float32).unsqueeze(0)
            est_dsp = self.tasnet(t_dsp).squeeze(0).numpy()
            
        results = []
        
        for i in range(2):
            print(f" \n--- Processing Speaker Track {i+1} ---")
            
            # Phase 4: Biometrics
            print(f" [{i+1}] Running ECAPA-TDNN Biometrics...")
            peak_raw = np.max(np.abs(est_raw[i])) + 1e-8
            norm_raw = (est_raw[i] / peak_raw * 0.9).astype(np.float32)
            t_norm = torch.tensor(norm_raw).unsqueeze(0)
            
            with torch.no_grad():
                emb = self.ecapa.encode_batch(t_norm).squeeze().numpy()
                
            speaker_name, confidence = self._find_match(emb)
            
            # Phase 5a: Whisper ASR
            
            print(f" [{i+1}] Running Whisper Transcription...")
            # Use the volume-boosted 'norm_raw' audio and enable VAD to kill hallucinations
            segments, _ = self.whisper.transcribe(
                norm_raw, 
                beam_size=5, 
                language="en", 
                vad_filter=True
            )
            transcript = " ".join([s.text for s in segments]).strip()
            
            if not transcript:
                transcript = "[Silence / Unintelligible]"
                
            # Phase 5b: Cognitive LLM
            print(f" [{i+1}] Routing to local Phi-3 LLM...")
            llm_data = self._get_llm_response(speaker_name, transcript)
            
            # Phase 6: Silero TTS
            print(f" [{i+1}] Synthesizing Neural Voice Response...")
            tts_filename = f"tts_{uuid.uuid4().hex[:8]}.wav"
            tts_path = os.path.join(self.output_dir, tts_filename)
            
            try:
                with torch.no_grad():
                    # Generate audio tensor
                    audio_tensor = self.tts_model.apply_tts(
                        text=llm_data["response_text"],
                        speaker='en_0', # You can change to en_1, en_2 for different voices
                        sample_rate=16000
                    )
                # Save the tensor to a .wav file
                sf.write(tts_path, audio_tensor.numpy(), 16000)
            except Exception as e:
                print(f" [!] TTS Error: {e}")
                sf.write(tts_path, np.zeros(16000), 16000)
            
            # Package this speaker's telemetry
            results.append({
                "speaker": llm_data["speaker"],
                "confidence": f"{confidence * 100:.1f}%",
                "transcript": transcript,
                "intent": llm_data["detected_intent"],
                "action": llm_data["action_triggered"],
                "ai_response": llm_data["response_text"],
                "tts_audio_url": f"/audio/{tts_filename}" # Frontend URL
            })
            
        return {
            "status": "success",
            "telemetry": {
                "sample_rate": f"{sr}Hz",
                "sources_detected": 2
            },
            "results": results
        }

    def _find_match(self, track_embedding):
        best_match = "Unknown Stranger"
        highest_similarity = -1.0
        for name, ref_embedding in self.speaker_db.items():
            similarity = 1.0 - cosine(track_embedding, ref_embedding)
            if similarity > highest_similarity:
                highest_similarity = similarity
                best_match = name
        return best_match, highest_similarity

    def _get_llm_response(self, speaker_label, transcript):
        friendly_name = "Vishal" if "Speaker_1" in speaker_label else "Matrix Teammate" if "Speaker_2" in speaker_label else speaker_label
        
        if transcript == "[Silence / Unintelligible]":
             return {
                 "speaker": friendly_name, 
                 "detected_intent": "NONE", 
                 "action_triggered": "NONE", 
                 "response_text": "..."
             }

        prompt = f"""
        You are the on-device cognitive router for VoicePrism.
        Analyze the following input:
        SPEAKER: {friendly_name}
        TRANSCRIPT: "{transcript}"
        
        Classify intent into exactly one of these: SMART_HOME_CONTROL, FINANCIAL_QUERY, GENERAL_CONVERSATION.
        Respond addressing the speaker by name.
        
        You MUST return ONLY valid JSON using this exact format:
        {{"speaker": "{friendly_name}", "detected_intent": "...", "action_triggered": "...", "response_text": "..."}}
        """
        try:
            response = ollama.generate(
                model='phi3',
                prompt=prompt,
                format='json',
                options={'temperature': 0.1}
            )
            return json.loads(response['response'].strip())
        except Exception as e:
            print(f"  [!] Local LLM Error: {e}")
            return {
                "speaker": friendly_name, 
                "detected_intent": "SYSTEM_ERROR", 
                "action_triggered": "NONE", 
                "response_text": f"I processed your audio locally, {friendly_name}, but my cognitive router failed."
            }
