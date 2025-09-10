🧠 GOAL
Stream a live Twilio call to the browser, analyze the audio using YAMNet (TensorFlow Lite) on the server in real-time, and display live classification tags (e.g., “Speech,” “Music,” “Silence”) in the UI alongside audio playback.

✅ UPDATED HIGH-LEVEL COMPONENTS
[Twilio Call]
    └── <Stream> → FastAPI (WebSocket)
        └── Decode μ-law
        └── Buffer & resample
        ├──→ Stream to browser via WebSocket for playback
        └──→ Run YAMNet (16kHz PCM) in async loop
               └──→ Broadcast classification label to clients
🧱 NEW ARCHITECTURE COMPONENTS
1. Audio Buffering Layer
Collects clean PCM audio chunks (16kHz mono) into short sliding windows (1 sec = 16000 samples).

Required for YAMNet, which needs ~1 second of audio.

2. YAMNet Inference Loop
Runs asynchronously, analyzes buffered audio every 1 second (or N milliseconds).

YAMNet is pre-loaded as a TensorFlow Lite model.

Outputs label and confidence.

3. UI Classification Status
JS client subscribes to a ws://.../classification WebSocket.

Displays live tags (e.g., "Speech", "Music", etc.) alongside audio.

🔁 DATA FLOW OVERVIEW
┌────────────┐
│ Twilio Call│
└─────┬──────┘
      ▼
[Twilio WebSocket]
      ▼
Decode μ-law → PCM 8kHz
      ▼
Resample → PCM 16kHz
      ▼
  ┌────────────┬────────────┐
  │ Send to UI │ Buffer for │
  │ via WebSocket          │
  │            │ YAMNet     │
  └────────────┴────────────┘
                   ▼
              Run YAMNet
                   ▼
       Broadcast classification tag
                 (WebSocket)

🔧 IMPLEMENTATION PLAN
📁 yamnet_classifier.py
A module for loading and running YAMNet.

import numpy as np
import tensorflow as tf
import tensorflow_hub as hub
import librosa

# Load labels
with open("yamnet_class_map.csv", "r") as f:
    CLASS_NAMES = [line.strip() for line in f.readlines()]

class YamnetWrapper:
    def __init__(self):
        self.model = hub.load('https://tfhub.dev/google/yamnet/1')

    def predict(self, pcm16k: bytes):
        # Convert to float32 np.array in [-1, 1]
        audio = np.frombuffer(pcm16k, dtype=np.int16).astype(np.float32) / 32768.0
        # Run model
        scores, embeddings, spectrogram = self.model(audio)
        mean_scores = np.mean(scores, axis=0)
        top_class = np.argmax(mean_scores)
        return CLASS_NAMES[top_class], float(mean_scores[top_class])
📁 app.py (Updated)
Add:

from yamnet_classifier import YamnetWrapper
from collections import deque
import time

yamnet = YamnetWrapper()

# Holds last 1 second of 16kHz mono PCM samples (float32)
pcm_buffer = deque(maxlen=16000)  # ~1 second at 16kHz
classification_clients = set()

@app.websocket("/classification")
async def classification_ws(websocket: WebSocket):
    await websocket.accept()
    classification_clients.add(websocket)
    try:
        while True:
            await asyncio.sleep(10)
    finally:
        classification_clients.remove(websocket)

async def classify_audio_loop():
    while True:
        if len(pcm_buffer) == 16000:
            pcm_np = np.array(pcm_buffer, dtype=np.float32)
            pcm_bytes = (pcm_np * 32768).astype(np.int16).tobytes()
            label, confidence = yamnet.predict(pcm_bytes)
            msg = {"label": label, "confidence": confidence}
            coros = [ws.send_text(json.dumps(msg)) for ws in classification_clients.copy()]
            await asyncio.gather(*coros, return_exceptions=True)
        await asyncio.sleep(0.5)  # Tune frequency of inference

@app.on_event("startup")
async def on_startup():
    asyncio.create_task(classify_audio_loop())

async def broadcast_pcm(data: bytes):
    # Convert to float32 for classification
    pcm_samples = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
    pcm_buffer.extend(pcm_samples)

    coros = [ws.send_bytes(data) for ws in clients.copy()]
    await asyncio.gather(*coros, return_exceptions=True)
🌐 FRONTEND UI (Updated)
index.html
<div>
  <h2>Live Classification:</h2>
  <div id="label">Waiting...</div>
</div>

<script>
  const labelDiv = document.getElementById("label");
  const labelWS = new WebSocket("wss://yourdomain.com/classification");

  labelWS.onmessage = (event) => {
    const data = JSON.parse(event.data);
    labelDiv.innerText = `${data.label} (${(data.confidence * 100).toFixed(1)}%)`;
  };
</script>
🚀 PERFORMANCE STRATEGY
🧠 YAMNet runs async in a separate loop every 500ms–1s.

🪵 Sliding buffer for audio ensures clean, synchronized inference input.

🎧 Audio to client is independent from analysis—no extra delay.

🧮 Pre-load TensorFlow and YAMNet model at startup to avoid cold starts.

💻 Use tensorflow-cpu or TFLite on server if GPU not needed (light model).

⚙️ DEPLOYMENT NOTES
RAM usage is low; YAMNet model is small (~13MB).

For large scale:

Use task queues for inference offloading (e.g., Celery + Redis).

Stream audio to a queue or Kafka for ML pipelines.

📦 REQUIREMENTS (requirements.txt)
fastapi
uvicorn
twilio
numpy
scipy
tensorflow
tensorflow_hub
librosa
✅ FUTURE ENHANCEMENTS
Buffer and classify overlapping windows for more accurate results.

Visualize confidence graph over time.

Allow multi-label classification instead of top-1 only.

Add categories filter (e.g., show only "speech/music/silence").

Save classifications to database for later analysis.