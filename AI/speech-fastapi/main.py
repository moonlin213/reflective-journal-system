import numpy as np
import queue
import threading
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from faster_whisper import WhisperModel
import sounddevice as sd
import asyncio

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Audio parameters
sample_rate = 16000
block_duration = 0.5
channels = 1
frames_per_block = int(sample_rate * block_duration)

audio_queue = queue.Queue()

# Load model
model = WhisperModel("small.en", device="cpu", compute_type="int16")

# Audio callback
def audio_callback(indata, frames, time, status):
    if status:
        print(status)
    audio_queue.put(indata.copy())

# Recorder thread
def recorder():
    with sd.InputStream(
        samplerate=sample_rate,
        channels=channels,
        callback=audio_callback,
        blocksize=frames_per_block
    ):
        print("Listening on server mic...")
        while True:
            sd.sleep(100)

threading.Thread(target=recorder, daemon=True).start()


@app.websocket("/ws/transcribe/")
async def websocket_transcribe(websocket: WebSocket):
    await websocket.accept()
    buffer = []

    try:
        while True:
            # Non-blocking check for audio
            while not audio_queue.empty():
                block = audio_queue.get()
                buffer.append(block)

            if buffer:
                audio_data = np.concatenate(buffer)
                buffer = []

                # Convert to float32
                audio_data = audio_data.flatten().astype(np.float32)

                # Transcribe small chunk immediately
                segments, info = model.transcribe(audio_data, language="en", beam_size=1)
                transcript_text = " ".join(s.text for s in segments).strip()

                # Send live transcript
                await websocket.send_text(transcript_text)

            # Short sleep to avoid busy-wait
            await asyncio.sleep(0.1)

    except WebSocketDisconnect:
        print("Client disconnected")

