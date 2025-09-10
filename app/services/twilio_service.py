import logging
import os
from typing import Optional
from urllib.parse import urljoin

from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

logger = logging.getLogger(__name__)

class TwilioService:
    """Service class for essential Twilio operations."""

    def __init__(self):
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.phone_number = os.getenv("TWILIO_NUMBER")
        self.base_url = os.getenv("NGROK_URL") or os.getenv("BASE_URL", "http://localhost:8000")

        if self.account_sid and self.auth_token:
            self.client = Client(self.account_sid, self.auth_token)
        else:
            self.client = None
            logger.warning("Twilio client not initialized - missing TWILIO_ACCOUNT_SID or TWILIO_AUTH_TOKEN")

    def is_configured(self) -> bool:
        """Check if Twilio is properly configured."""
        return all([self.client, self.account_sid, self.auth_token, self.phone_number])

    def get_webhook_url(self, path: str) -> str:
        """Constructs the full webhook URL."""
        return urljoin(self.base_url, path)

    def make_outbound_call(self, to_number: str) -> Optional[str]:
        """Make an outbound call."""
        if not self.is_configured():
            logger.error("Twilio is not configured for outbound calls.")
            return None

        try:
            webhook_url = self.get_webhook_url('/twilio/webhook')
            logger.info(f"Making outbound call to {to_number} with webhook {webhook_url}")
            
            call = self.client.calls.create(
                to=to_number,
                from_=self.phone_number,
                url=webhook_url,
                method="POST"
            )
            logger.info(f"Outbound call initiated with SID: {call.sid}")
            return call.sid
        except TwilioRestException as e:
            logger.error(f"Error making outbound call: {e}")
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred while making outbound call: {e}")
            return None