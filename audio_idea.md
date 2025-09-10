import numpy as np
import audioop
import soxr
import webrtcvad


vad = webrtcvad.Vad(3)  # Set aggressiveness mode (0-3)
def is_speech(audio_data: bytes) -> bool:
    """Check if the audio data contains speech using VAD."""
    # Check if audio data is empty
    return vad.is_speech(audio_data, 8000)

def mulaw_to_openai_pcm(mulaw_bytes: bytes) -> np.ndarray:
    """
    Convert μ-law encoded audio to PCM format.
    This function converts μ-law encoded audio data to PCM format and resamples it from 8kHz to 24kHz.
    The input audio data is expected to be in μ-law format, and the output will be a NumPy array of
    int16 PCM samples.
    Args:
        mulaw_bytes (bytes): The μ-law encoded audio data.
    Returns:
        np.ndarray: The PCM audio data resampled to 24kHz.
    """
    pcm = audioop.ulaw2lin(mulaw_bytes, 2)
    audio_np = np.frombuffer(pcm, dtype=np.int16)

    # Resample from 8kHz to 24kHz, maintaining int16 format
    audio_24k = soxr.resample(audio_np, 8000, 24000)

    # Return as int16 instead of converting to float32
    return audio_24k.astype(np.int16)


def openai_audio_to_twilio_mulaw(audio_data: np.ndarray) -> bytes:
    """
    Convert OpenAI PCM audio to Twilio μ-law format.
    This function converts PCM audio data to μ-law format and resamples it from 24kHz to 8kHz.
    The input audio data is expected to be in PCM format, and the output will be μ-law encoded bytes.
    Args:
        audio_data (np.ndarray): The PCM audio data.
    Returns:
        bytes: The μ-law encoded audio data.
    """
    # Normalize dtype
    if audio_data.dtype == np.int16:
        audio_data = audio_data.astype(np.float32) / 32768.0
    elif audio_data.dtype != np.float32:
        raise ValueError(f"Unsupported dtype: {audio_data.dtype}")

    # Resample from 24kHz → 8kHz
    resampled = soxr.resample(audio_data, 24000, 8000)

    # Convert to int16
    resampled_int16 = np.clip(resampled * 32768.0, -32768, 32767).astype(np.int16)

    # μ-law encode
    return audioop.lin2ulaw(resampled_int16.tobytes(), 2)