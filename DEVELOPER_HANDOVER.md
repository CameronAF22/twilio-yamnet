# Twilio Live Audio Streamer: Developer Handover Notes

## 1. Application Overview

This application is a minimalist web app designed for a single purpose: to initiate an outbound phone call via Twilio and stream the call's audio in real-time to the browser for playback.

The architecture is composed of a Python backend using the **FastAPI** framework and a vanilla JavaScript frontend that leverages the **Web Audio API** for robust, low-latency audio playback.

The core challenge and focus of this implementation is to provide smooth, glitch-free audio playback despite the inherent inconsistencies of network packet delivery (jitter). This is achieved through a combination of high-quality server-side audio processing and a client-side jitter buffer.

---

## 2. Backend Implementation

The backend is responsible for handling API requests, interacting with Twilio, processing the raw audio stream, and forwarding it to the browser client.

### Key File: `app/main.py`

This file contains the main FastAPI application logic, including API endpoints and WebSocket handling.

**Core Responsibilities:**

1.  **`/call` Endpoint**: Receives a phone number from the frontend and uses the `TwilioService` to initiate an outbound call.
2.  **`/twilio/webhook` Endpoint**: Responds to Twilio's webhook request. It correctly constructs a secure WebSocket URL (`wss://`) and returns a TwiML response to start a media stream.
3.  **`/ws/audio` WebSocket Endpoint**: Manages two types of connections:
    *   **Twilio Media Stream**: Receives raw µ-law audio packets from Twilio.
    *   **Browser Client**: Forwards processed audio to the connected browser.
4.  **Size-Based Audio Buffering**: To ensure smooth delivery, the server doesn't send audio to the browser immediately. It collects audio from Twilio into a buffer and sends it in fixed-size chunks (`4096` bytes). This provides a predictable stream for the client-side jitter buffer to consume.

**Full Code:**
```python
import asyncio
import json
import logging
import os
import base64
from pathlib import Path
from typing import Set

from dotenv import load_dotenv
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from twilio.twiml.voice_response import VoiceResponse, Start

from app.services.audio_service import AudioService
from app.services.twilio_service import TwilioService

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize services
audio_service = AudioService()
twilio_service = TwilioService()

# Initialize FastAPI app
app = FastAPI(
    title="Simple Twilio Audio Streamer",
    description="A simple app to stream Twilio call audio to a browser.",
    version="1.0.0"
)

# --- Audio Buffering Configuration ---
# We will send audio in chunks of 4096 bytes. This is a common size for audio processing
# and provides a good balance between latency and efficiency.
AUDIO_CHUNK_SIZE = 4096
audio_buffer = bytearray()
buffer_lock = asyncio.Lock()

class ConnectionManager:
    def __init__(self):
        self.browser_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.browser_connections.add(websocket)
        logger.info(f"Browser client connected: {websocket.client}. Total clients: {len(self.browser_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.browser_connections:
            self.browser_connections.remove(websocket)
            logger.info(f"Browser client disconnected: {websocket.client}. Total clients: {len(self.browser_connections)}")

    async def broadcast(self, data: bytes):
        if not data:
            return
        for connection in list(self.browser_connections):
            try:
                await connection.send_bytes(data)
            except (WebSocketDisconnect, RuntimeError):
                self.disconnect(connection)
            except Exception as e:
                logger.error(f"Error broadcasting to client {connection.client}: {e}")
                self.disconnect(connection)

manager = ConnectionManager()

@app.post("/call")
async def make_call(request: Request):
    """Initiate an outbound call to a phone number."""
    try:
        data = await request.json()
        phone_number = data.get("phone_number")

        if not phone_number:
            return {"success": False, "error": "Phone number is required"}

        call_sid = twilio_service.make_outbound_call(phone_number)
        if call_sid:
            logger.info(f"Outbound call initiated to {phone_number} with SID: {call_sid}")
            return {"success": True, "call_sid": call_sid}
        else:
            logger.error(f"Failed to initiate call to {phone_number}")
            return {"success": False, "error": "Failed to initiate call"}
    except Exception as e:
        logger.error(f"Error in /call endpoint: {e}")
        return {"success": False, "error": str(e)}

@app.post("/twilio/webhook")
async def twilio_webhook(request: Request):
    """Handle Twilio webhook to start media stream."""
    logger.info("Twilio webhook received")
    try:
        http_scheme = request.headers.get("x-forwarded-proto", request.url.scheme)
        ws_scheme = "wss" if http_scheme == "https" else "ws"
        host = request.headers.get("host")

        if not host:
            logger.error("Host header is missing, cannot construct WebSocket URL.")
            return HTMLResponse(content="<Response><Say>An error occurred due to a server configuration issue.</Say></Response>", media_type="application/xml")

        websocket_url = f"{ws_scheme}://{host}/ws/audio"
        logger.info(f"Replying to Twilio with TwiML. Starting media stream to: {websocket_url}")

        response = VoiceResponse()
        start = Start()
        start.stream(url=websocket_url)
        response.append(start)
        response.pause(length=600)

        return HTMLResponse(content=str(response), media_type="application/xml")
    except Exception as e:
        logger.error(f"Error in Twilio webhook: {e}", exc_info=True)
        return HTMLResponse(content="<Response><Say>An error occurred.</Say></Response>", media_type="application/xml")

@app.websocket("/ws/audio")
async def audio_websocket(websocket: WebSocket):
    """Handle WebSocket connections from Twilio and browsers."""
    is_twilio_connection = "Twilio" in websocket.headers.get("user-agent", "")

    if is_twilio_connection:
        await websocket.accept()
        logger.info(f"Twilio media stream connected: {websocket.client}")
        try:
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)

                if message.get("event") == "media":
                    payload = message["media"]["payload"]
                    audio_chunk = base64.b64decode(payload)
                    pcm_s16le = audio_service.process_twilio_audio(audio_chunk)
                    
                    if pcm_s16le:
                        async with buffer_lock:
                            audio_buffer.extend(pcm_s16le)
                            # While the buffer has enough data for a full chunk, process and send it
                            while len(audio_buffer) >= AUDIO_CHUNK_SIZE:
                                chunk_to_send = audio_buffer[:AUDIO_CHUNK_SIZE]
                                # Remove the chunk from the buffer
                                del audio_buffer[:AUDIO_CHUNK_SIZE]
                                await manager.broadcast(chunk_to_send)

                elif message.get("event") == "stop":
                    logger.info("Twilio media stream stopped.")
                    # Send any remaining audio in the buffer
                    async with buffer_lock:
                        if audio_buffer:
                            await manager.broadcast(bytes(audio_buffer))
                            audio_buffer.clear()
                    break
        except WebSocketDisconnect as e:
            logger.warning(f"Twilio media stream disconnected: Code {e.code}, Reason: {e.reason}")
        except Exception as e:
            logger.error(f"Error in Twilio WebSocket handling: {e}", exc_info=True)
        finally:
            logger.info(f"Closing Twilio media stream connection: {websocket.client}")
    else:
        await manager.connect(websocket)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect as e:
            logger.warning(f"Browser client disconnected: Code {e.code}, Reason: {e.reason}")
        except Exception as e:
            logger.error(f"Error in browser WebSocket handling: {e}", exc_info=True)
        finally:
            manager.disconnect(websocket)

# Mount static files for frontend after all API routes are defined
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="static")

@app.on_event("startup")
async def startup_event():
    logger.info("Application startup.")
    if not twilio_service.is_configured():
        logger.warning("Twilio credentials are not fully configured in .env file.")
    else:
        logger.info("Twilio service is configured.")
        logger.info(f"Twilio Webhook URL should be set to: {twilio_service.get_webhook_url('/twilio/webhook')}")
```

### Key File: `app/services/audio_service.py`

This service handles the critical audio transformations.

**Core Responsibilities:**

1.  **µ-law to PCM Conversion**: Uses Python's standard `audioop` library to reliably convert Twilio's 8-bit µ-law audio into 16-bit linear PCM.
2.  **High-Quality Resampling**: Uses the professional-grade `soxr` library (the SoX Resampler) to resample the audio from 8kHz to the 16kHz required for browser playback. This is crucial for audio clarity.

**Full Code:**
```python
import logging
import audioop
import numpy as np
import soxr

logger = logging.getLogger(__name__)

class AudioService:
    """
    Service class for audio processing using the high-quality SoX Resampler.
    """

    def __init__(self):
        self.twilio_sample_rate = 8000
        self.target_sample_rate = 16000
        self.audio_width = 2  # 2 bytes for 16-bit linear PCM

    def process_twilio_audio(self, audio_chunk: bytes) -> bytes:
        """
        Processes a raw µ-law audio chunk from Twilio by:
        1. Converting it to 16-bit linear PCM.
        2. Resampling from 8kHz to 16kHz using the SoX Resampler for high quality.
        """
        try:
            # 1. Convert µ-law bytes to 16-bit linear PCM bytes
            pcm_bytes = audioop.ulaw2lin(audio_chunk, self.audio_width)

            # 2. Convert bytes to a numpy array of int16 samples
            pcm_samples_8khz = np.frombuffer(pcm_bytes, dtype=np.int16)

            # 3. Resample using soxr. It preserves the int16 dtype for efficiency.
            resampled_samples_16khz = soxr.resample(
                pcm_samples_8khz,
                in_rate=self.twilio_sample_rate,
                out_rate=self.target_sample_rate
            )

            # 4. Convert the resampled numpy array back to bytes
            return resampled_samples_16khz.tobytes()

        except audioop.error as e:
            logger.error(f"Audioop error processing audio chunk: {e}")
            return b''
        except Exception as e:
            logger.error(f"Unexpected error processing audio chunk: {e}", exc_info=True)
            return b''
```

---

## 3. Frontend Implementation

The frontend is responsible for initiating the call and, most importantly, for playing the audio stream smoothly.

### Key File: `frontend/js/app.js`

This is the main entry point for the frontend logic.

**Core Responsibilities:**

1.  **Call Initiation**: Handles the form submission, sending the phone number to the backend's `/call` endpoint.
2.  **Audio Pipeline Setup**: On the user's first interaction (clicking "Call"), it initializes the `AudioContext` and loads the custom `AudioWorklet` processor. This is required by browsers to allow audio playback.
3.  **WebSocket Management**: Establishes a WebSocket connection to `/ws/audio` and, upon receiving audio data, forwards it directly to the `AudioWorklet` for processing.

**Full Code:**
```javascript
document.addEventListener('DOMContentLoaded', () => {
    const callForm = document.getElementById('call-form');
    const phoneNumberInput = document.getElementById('phone-number');
    const callButton = document.getElementById('call-button');
    const statusDisplay = document.getElementById('status-display');

    let audioContext;
    let audioWorkletNode;
    let ws;

    const updateStatus = (message, statusClass) => {
        statusDisplay.textContent = message;
        statusDisplay.className = `status-${statusClass}`;
    };

    const initAudioPlayback = async () => {
        if (audioContext) return;

        try {
            audioContext = new (window.AudioContext || window.webkitAudioContext)({
                sampleRate: 16000
            });

            if (audioContext.state === 'suspended') {
                await audioContext.resume();
            }

            // Load the custom audio processor
            await audioContext.audioWorklet.addModule('/js/audio-processor.js');

            // Create an AudioWorkletNode
            audioWorkletNode = new AudioWorkletNode(audioContext, 'audio-player-processor');

            // Connect the node to the audio output (speakers)
            audioWorkletNode.connect(audioContext.destination);
            
            console.log('AudioWorklet pipeline initialized successfully.');

        } catch (error) {
            console.error('Error initializing Web Audio API with AudioWorklet:', error);
            updateStatus('Error initializing audio playback.', 'error');
            throw error;
        }
    };

    const initWebSocket = () => {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/audio`;

        ws = new WebSocket(wsUrl);

        ws.onopen = () => {
            console.log('WebSocket connection established.');
            updateStatus('Connected. Waiting for audio...', 'connected');
        };

        ws.onmessage = async (event) => {
            if (event.data instanceof Blob && audioWorkletNode) {
                const arrayBuffer = await event.data.arrayBuffer();
                // Convert 16-bit PCM to Float32 and normalize
                const pcm16 = new Int16Array(arrayBuffer);
                const pcmFloat32 = new Float32Array(pcm16.length);
                for (let i = 0; i < pcm16.length; i++) {
                    pcmFloat32[i] = pcm16[i] / 32768.0;
                }
                // Send the audio data to the AudioWorklet processor
                audioWorkletNode.port.postMessage(pcmFloat32);
            }
        };

        ws.onclose = () => {
            console.log('WebSocket connection closed.');
            updateStatus('Disconnected', 'disconnected');
            if (audioContext) {
                audioContext.close().then(() => {
                    audioContext = null;
                    audioWorkletNode = null;
                });
            }
            callButton.disabled = false;
        };

        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            updateStatus('Connection Error', 'error');
        };
    };

    callForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const phoneNumber = phoneNumberInput.value;

        if (!phoneNumber) {
            updateStatus('Please enter a phone number.', 'error');
            return;
        }

        // Initialize audio context on user gesture
        try {
            await initAudioPlayback();
        } catch (error) {
            return; // Stop if audio context fails
        }

        updateStatus(`Calling ${phoneNumber}...`, 'calling');
        callButton.disabled = true;

        try {
            const response = await fetch('/call', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ phone_number: phoneNumber }),
            });

            const result = await response.json();

            if (result.success) {
                updateStatus('Call initiated. Connecting to audio stream...', 'calling');
                initWebSocket();
            } else {
                throw new Error(result.error || 'Failed to initiate call.');
            }
        } catch (error) {
            console.error('Error making call:', error);
            updateStatus(`Error: ${error.message}`, 'error');
            callButton.disabled = false;
            if (audioContext) {
                audioContext.close();
                audioContext = null;
            }
        }
    });
});
```

### Key File: `frontend/js/audio-processor.js`

This is the most critical component for achieving smooth audio. It runs in a dedicated, high-priority audio thread, separate from the main UI thread, which is essential for preventing glitches.

**Core Responsibilities:**

1.  **Jitter Buffer**: The processor's main job is to act as a jitter buffer. It collects incoming audio packets, which may arrive at inconsistent intervals, and plays them out at a perfectly steady rate.
2.  **`RingBuffer`**: A highly efficient circular buffer is used to store the incoming audio data.
3.  **Playout Threshold**: The processor intentionally waits until a certain amount of audio (`25%` of its capacity) has been collected before it starts playing. This initial, slight delay creates a safety buffer that absorbs network jitter and prevents the buffer from running dry (which causes silence/gaps).
4.  **Underrun Handling**: If the buffer ever does run out of data, it stops playback and waits to re-buffer, preventing choppy sounds.

**Full Code:**
```javascript
/**
 * A robust AudioWorkletProcessor that implements a jitter buffer using a RingBuffer.
 * This smooths out audio playback by introducing a small, controlled latency,
 * which absorbs variations in network packet arrival times.
 */

/**
 * A highly efficient circular buffer implementation for audio data.
 */
class RingBuffer {
    constructor(capacity) {
        this.buffer = new Float32Array(capacity);
        this.capacity = capacity;
        this.writeIndex = 0;
        this.readIndex = 0;
        this.size = 0;
    }

    /**
     * Writes data to the buffer.
     * @param {Float32Array} data - The data to write.
     * @returns {number} The number of samples written.
     */
    write(data) {
        const availableSpace = this.capacity - this.size;
        if (data.length > availableSpace) {
            console.warn(`Buffer overflow: dropping ${data.length - availableSpace} samples.`);
            data = data.subarray(0, availableSpace);
        }

        const firstPart = Math.min(data.length, this.capacity - this.writeIndex);
        const secondPart = data.length - firstPart;

        this.buffer.set(data.subarray(0, firstPart), this.writeIndex);
        if (secondPart > 0) {
            this.buffer.set(data.subarray(firstPart), 0);
        }

        this.writeIndex = (this.writeIndex + data.length) % this.capacity;
        this.size += data.length;
        return data.length;
    }

    /**
     * Reads data from the buffer.
     * @param {Float32Array} outputArray - The array to write the data into.
     * @returns {number} The number of samples read.
     */
    read(outputArray) {
        const readable = this.size;
        if (outputArray.length > readable) {
            console.warn(`Buffer underflow: requested ${outputArray.length}, available ${readable}.`);
            // Fill the entire output with silence if we can't satisfy the read
            outputArray.fill(0);
            return 0; // Indicate nothing was read from the buffer
        }

        const firstPart = Math.min(outputArray.length, this.capacity - this.readIndex);
        const secondPart = outputArray.length - firstPart;

        outputArray.set(this.buffer.subarray(this.readIndex, this.readIndex + firstPart), 0);
        if (secondPart > 0) {
            outputArray.set(this.buffer.subarray(0, secondPart), firstPart);
        }

        this.readIndex = (this.readIndex + outputArray.length) % this.capacity;
        this.size -= outputArray.length;
        return outputArray.length;
    }
}

class AudioPlayerProcessor extends AudioWorkletProcessor {
    constructor() {
        super();
        // Create a buffer that can hold 2 seconds of audio at the current sample rate.
        // This provides a generous cushion for network jitter.
        const bufferCapacity = sampleRate * 2; 
        this.jitterBuffer = new RingBuffer(bufferCapacity);
        
        // We won't start playing until the buffer is at least 25% full.
        // This pre-buffering is the key to absorbing jitter.
        this.playoutThreshold = bufferCapacity * 0.25;
        this.isPlaying = false;

        this.port.onmessage = (event) => {
            this.jitterBuffer.write(event.data);
        };
    }

    process(inputs, outputs, parameters) {
        const outputChannel = outputs[0][0];
        const bufferSize = outputChannel.length;

        // Check if we should start or continue playing.
        if (!this.isPlaying && this.jitterBuffer.size >= this.playoutThreshold) {
            console.log("Buffer threshold reached. Starting playback.");
            this.isPlaying = true;
        } else if (this.isPlaying && this.jitterBuffer.size < bufferSize) {
            // If the buffer runs dry, stop playing and wait to re-buffer.
            console.warn("Buffer ran dry. Stopping playback to re-buffer.");
            this.isPlaying = false;
        }

        if (this.isPlaying) {
            // If we are in a playing state, read data from our jitter buffer.
            this.jitterBuffer.read(outputChannel);
        } else {
            // Otherwise, output silence.
            outputChannel.fill(0);
        }

        // Return true to keep the processor alive.
        return true;
    }
}

registerProcessor('audio-player-processor', AudioPlayerProcessor);
```