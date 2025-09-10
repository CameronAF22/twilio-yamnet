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