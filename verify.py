"""
VoicePrism - Phase 0 Verification Script
Run this after setup_phase0.sh completes (and Ollama model pull, see bottom of file).
This confirms every major library loads and runs a minimal operation.
"""

import sys

def check(name, fn):
    try:
        fn()
        print(f"[ OK ]  {name}")
        return True
    except Exception as e:
        print(f"[FAIL]  {name}  ->  {e}")
        return False


def check_torch():
    import torch
    x = torch.rand(2, 3)
    assert x.shape == (2, 3)
    print(f"        torch version: {torch.__version__}, CPU threads: {torch.get_num_threads()}")


def check_torchaudio():
    import torchaudio
    print(f"        torchaudio version: {torchaudio.__version__}")


def check_librosa():
    import librosa
    import numpy as np
    y = np.random.randn(16000)
    sr = 16000
    stft = librosa.stft(y)
    assert stft.shape[1] > 0


def check_scipy_signal():
    from scipy.signal import butter, lfilter
    import numpy as np
    b, a = butter(4, 0.2)
    y = lfilter(b, a, np.random.randn(1000))
    assert len(y) == 1000


def check_asteroid():
    from asteroid.models import ConvTasNet
    # Just check the class loads - downloading pretrained weights happens on first real use
    print("        Asteroid ConvTasNet class loaded (pretrained weights load on first use)")


def check_speechbrain():
    import speechbrain
    print(f"        speechbrain version: {speechbrain.__version__}")


def check_silero_vad():
    import torch
    # This will download the model on first run (~1-2 MB), needs internet
    model, utils = torch.hub.load(
        repo_or_dir='snakers4/silero-vad',
        model='silero_vad',
        force_reload=False,
        onnx=False
    )
    print("        Silero VAD loaded successfully")


def check_faster_whisper():
    from faster_whisper import WhisperModel
    print("        faster-whisper import OK (model downloads on first transcribe call)")


def check_onnxruntime():
    import onnxruntime as ort
    print(f"        onnxruntime version: {ort.__version__}, providers: {ort.get_available_providers()}")


def check_fastapi():
    import fastapi
    import uvicorn
    import websockets
    print(f"        fastapi version: {fastapi.__version__}")


def check_sklearn():
    from sklearn.cluster import KMeans
    import numpy as np
    km = KMeans(n_clusters=2, n_init=10).fit(np.random.rand(10, 2))
    assert len(km.labels_) == 10


def check_jiwer():
    import jiwer
    wer = jiwer.wer("hello world", "hello word")
    assert 0 <= wer <= 1


def check_pyroomacoustics():
    import pyroomacoustics as pra
    print(f"        pyroomacoustics version: {pra.__version__}")


def check_streamlit():
    import streamlit
    print(f"        streamlit version: {streamlit.__version__}")


if __name__ == "__main__":
    print("=" * 50)
    print(" VoicePrism Phase 0 - Library Verification")
    print("=" * 50)
    print()

    results = []
    results.append(check("PyTorch", check_torch))
    results.append(check("Torchaudio", check_torchaudio))
    results.append(check("Librosa", check_librosa))
    results.append(check("SciPy signal processing", check_scipy_signal))
    results.append(check("Asteroid (Conv-TasNet)", check_asteroid))
    results.append(check("SpeechBrain (ECAPA-TDNN)", check_speechbrain))
    results.append(check("Silero VAD (downloads on first run)", check_silero_vad))
    results.append(check("faster-whisper", check_faster_whisper))
    results.append(check("ONNX Runtime", check_onnxruntime))
    results.append(check("FastAPI + WebSockets", check_fastapi))
    results.append(check("scikit-learn", check_sklearn))
    results.append(check("jiwer (WER metric)", check_jiwer))
    results.append(check("pyroomacoustics", check_pyroomacoustics))
    results.append(check("Streamlit", check_streamlit))

    print()
    print("=" * 50)
    passed = sum(results)
    total = len(results)
    print(f" {passed}/{total} checks passed")
    if passed == total:
        print(" Environment ready. Proceed to Phase 1.")
    else:
        print(" Fix failed checks before proceeding.")
    print("=" * 50)

    print()
    print("NOTE: Ollama is checked separately. Run these manually:")
    print("  ollama pull phi3:mini")
    print("  ollama run phi3:mini 'Say hello in 3 words'")
