import asyncio
import base64
import json
import logging
import os
from pathlib import Path
from typing import Set

from dotenv import load_dotenv
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from twilio.twiml.voice_response import Start, VoiceResponse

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