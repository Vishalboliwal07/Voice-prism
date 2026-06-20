import os
import tempfile
import uvicorn
from fastapi import FastAPI, File, UploadFile, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from pipeline import VoicePrismPipeline

# --- Initialize FastAPI ---
app = FastAPI(title="VoicePrism Core API")

# Ensure the output directory exists and mount it so Streamlit can access the TTS audio files
os.makedirs("api_outputs", exist_ok=True)
app.mount("/audio", StaticFiles(directory="api_outputs"), name="audio")

# --- Dummy Route for Favicon ---
@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    # Returns a dummy 204 No Content status to quiet the browser
    return Response(status_code=204)

# --- Boot the Deep-Tech Core ---
# This initializes Conv-TasNet, ECAPA-TDNN, Whisper, Ollama, and Silero into RAM
pipeline = VoicePrismPipeline()

# --- Main API Endpoint ---
@app.post("/api/process_conversation")
async def process_conversation(audio_file: UploadFile = File(...)):
    print(f"\n[API] Ingesting live audio stream: {audio_file.filename}")
    
    # Save the incoming buffer to a temporary file for processing
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        tmp.write(await audio_file.read())
        tmp_path = tmp.name

    try:
        # Run the 6-phase pipeline
        result = await pipeline.process_audio(tmp_path)
        return JSONResponse(content=result)
        
    except Exception as e:
        print(f"[!] Pipeline Error: {e}")
        return JSONResponse(status_code=500, content={"error": str(e), "status": "failed"})
        
    finally:
        # Clean up the temporary ingest file to save disk space
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

if __name__ == "__main__":
    # Start the local server on port 8000
    uvicorn.run("main:app", host="0.0.0.0", port=8000, log_level="info")
