"""
Meeting client for joining video calls using Daily.co
"""
import asyncio
from typing import Optional, Callable
from daily import Daily, CallClient, EventHandler
from src.utils import Logger


class MeetingClient:
    """Handles meeting/video call integration using Daily.co"""

    def __init__(
        self,
        room_url: str,
        token: Optional[str] = None,
        on_audio: Optional[Callable] = None,
        on_participant_joined: Optional[Callable] = None,
        on_participant_left: Optional[Callable] = None,
    ):
        """
        Initialize meeting client

        Args:
            room_url: Daily.co room URL
            token: Optional meeting token for authentication
            on_audio: Callback for audio data
            on_participant_joined: Callback when participant joins
            on_participant_left: Callback when participant leaves
        """
        self.room_url = room_url
        self.token = token
        self.on_audio = on_audio
        self.on_participant_joined = on_participant_joined
        self.on_participant_left = on_participant_left

        self.client: Optional[CallClient] = None
        self.is_connected = False
        self.participants = {}

        # Initialize Daily
        Daily.init()

    async def join_meeting(self, bot_name: str = "InterviewBot") -> bool:
        """
        Join the meeting room

        Args:
            bot_name: Display name for the bot

        Returns:
            True if successfully joined, False otherwise
        """
        try:
            Logger.info(f"Joining meeting: {self.room_url}")

            # Create call client
            self.client = CallClient(event_handler=self._create_event_handler())

            # Join the call
            join_config = {
                "url": self.room_url,
                "client_settings": {
                    "inputs": {
                        "camera": False,  # No video for bot
                        "microphone": {
                            "isEnabled": True,
                            "settings": {
                                "deviceId": "default"
                            }
                        }
                    }
                },
                "user_name": bot_name,
            }

            if self.token:
                join_config["token"] = self.token

            await self.client.join(join_config)
            self.is_connected = True

            Logger.success(f"Successfully joined meeting as {bot_name}")
            return True

        except Exception as e:
            Logger.error(f"Failed to join meeting: {e}")
            return False

    def _create_event_handler(self) -> EventHandler:
        """Create event handler for Daily events"""

        class BotEventHandler(EventHandler):
            def __init__(self, parent):
                self.parent = parent

            async def on_participant_joined(self, participant):
                """Handle participant joined event"""
                participant_id = participant.get("id")
                participant_name = participant.get("user_name", "Unknown")

                self.parent.participants[participant_id] = participant
                Logger.info(f"Participant joined: {participant_name}")

                if self.parent.on_participant_joined:
                    await self.parent.on_participant_joined(participant)

            async def on_participant_left(self, participant):
                """Handle participant left event"""
                participant_id = participant.get("id")
                participant_name = participant.get("user_name", "Unknown")

                if participant_id in self.parent.participants:
                    del self.parent.participants[participant_id]

                Logger.info(f"Participant left: {participant_name}")

                if self.parent.on_participant_left:
                    await self.parent.on_participant_left(participant)

            async def on_audio_data(self, audio_data):
                """Handle incoming audio data"""
                if self.parent.on_audio:
                    await self.parent.on_audio(audio_data)

            async def on_error(self, error):
                """Handle errors"""
                Logger.error(f"Meeting error: {error}")

        return BotEventHandler(self)

    async def send_audio(self, audio_data: bytes):
        """Send audio data to the meeting"""
        if self.client and self.is_connected:
            try:
                await self.client.send_audio(audio_data)
            except Exception as e:
                Logger.error(f"Error sending audio: {e}")

    async def speak(self, text: str):
        """
        Convert text to speech and play in meeting
        Note: This is a placeholder - you would integrate with a TTS service
        """
        Logger.bot(f"Speaking: {text}")
        # TODO: Integrate with TTS service (e.g., ElevenLabs, Google TTS, etc.)
        # For now, just log the text

    async def leave_meeting(self):
        """Leave the meeting"""
        try:
            if self.client and self.is_connected:
                await self.client.leave()
                self.is_connected = False
                Logger.info("Left the meeting")

        except Exception as e:
            Logger.error(f"Error leaving meeting: {e}")

    def get_participants(self) -> dict:
        """Get list of current participants"""
        return self.participants

    def get_participant_count(self) -> int:
        """Get number of participants (excluding bot)"""
        return len(self.participants)
