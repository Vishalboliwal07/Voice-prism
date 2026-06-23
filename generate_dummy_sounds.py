import os
import torch
import numpy as np
import soundfile as sf
import librosa

# Set up directory
output_dir = "dummy_sounds"
os.makedirs(output_dir, exist_ok=True)

print("Loading Silero TTS to generate clean human commands...")
# Load local cached model
tts_model, _ = torch.hub.load(
    repo_or_dir='snakers4/silero-models',
    model='silero_tts',
    language='en',
    speaker='v3_en',
    trust_repo=True
)

# Text prompts to synthesize
prompts = {
    "command1": ("Turn on the living room lights", "en_0"), # Target user
    "command2": ("Check my financial balance", "en_1"),    # Alternate user
    "background_tv": ("Breaking news today the economy is growing rapidly with new investments", "en_2") # Background TV speaker
}

# Synthesize clean voices
wavs = {}
for name, (text, speaker) in prompts.items():
    print(f"Synthesizing: '{text}' using speaker {speaker}...")
    audio_tensor = tts_model.apply_tts(
        text=text,
        speaker=speaker,
        sample_rate=24000  # Silero only supports 8000, 24000, 48000
    )
    # Resample from 24kHz to 16kHz to match pipeline requirements
    audio_np = audio_tensor.numpy()
    audio_16k = librosa.resample(audio_np, orig_sr=24000, target_sr=16000)
    wavs[name] = audio_16k

# Pad array to equal lengths or specific lengths
def pad_to_match(a, b):
    max_len = max(len(a), len(b))
    a_padded = np.pad(a, (0, max_len - len(a)), mode='constant')
    b_padded = np.pad(b, (0, max_len - len(b)), mode='constant')
    return a_padded, b_padded

# Generate noise signals
def generate_noise(length, noise_type="white"):
    if noise_type == "white":
        return np.random.normal(0, 1, length)
    elif noise_type == "hum":
        # 50Hz electrical hum + harmonics
        t = np.arange(length) / 16000.0
        hum = np.sin(2 * np.pi * 50 * t) + 0.3 * np.sin(2 * np.pi * 100 * t)
        return hum
    return np.zeros(length)

# Add noise with a specific target SNR
def mix_with_snr(clean_signal, noise_signal, snr_db):
    clean_power = np.mean(clean_signal ** 2)
    noise_power = np.mean(noise_signal ** 2)
    
    if noise_power == 0:
        return clean_signal
        
    target_noise_power = clean_power / (10 ** (snr_db / 10.0))
    scale = np.sqrt(target_noise_power / (noise_power + 1e-8))
    
    mixed = clean_signal + scale * noise_signal
    mixed = mixed / (np.max(np.abs(mixed)) + 1e-8) * 0.9
    return mixed.astype(np.float32)

print("\nGenerating mixed test audio files...")

# File 1: Perfectly Audible Clean Command (No background noise)
clean_cmd = wavs["command1"]
clean_cmd = clean_cmd / (np.max(np.abs(clean_cmd)) + 1e-8) * 0.9
sf.write(os.path.join(output_dir, "1_perfectly_audible.wav"), clean_cmd, 16000)
print("Saved: 1_perfectly_audible.wav")

# File 2: Moderately Noisy Command (Human command mixed with a 50Hz hum and light white noise, SNR = 10dB)
hum = generate_noise(len(clean_cmd), "hum")
white = generate_noise(len(clean_cmd), "white")
combined_noise = hum + 0.5 * white
noisy_cmd = mix_with_snr(clean_cmd, combined_noise, snr_db=10.0)
sf.write(os.path.join(output_dir, "2_noisy_command.wav"), noisy_cmd, 16000)
print("Saved: 2_noisy_command.wav")

# File 3: Faint/Negligible Command (Command heavily buried under loud white noise, SNR = -5dB)
heavy_noise = generate_noise(len(clean_cmd), "white")
negligible_cmd = mix_with_snr(clean_cmd, heavy_noise, snr_db=-5.0)
sf.write(os.path.join(output_dir, "3_negligible_voice.wav"), negligible_cmd, 16000)
print("Saved: 3_negligible_voice.wav")

# File 4: Overlapping Voices (Target command mixed with a loud background TV report, SNR = 3dB)
cmd1, tv = pad_to_match(wavs["command1"], wavs["background_tv"])
mixed_voices = mix_with_snr(cmd1, tv, snr_db=3.0)
sf.write(os.path.join(output_dir, "4_overlapping_voices.wav"), mixed_voices, 16000)
print("Saved: 4_overlapping_voices.wav")

print("\nAll dummy sound files successfully generated in 'dummy_sounds/'!")
