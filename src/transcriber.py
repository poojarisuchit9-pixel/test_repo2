"""
Real-time transcription service using Deepgram
"""
import asyncio
from typing import Callable, Optional
from deepgram import (
    DeepgramClient,
    DeepgramClientOptions,
    LiveTranscriptionEvents,
    LiveOptions,
)
from src.utils import Logger


class TranscriptionService:
    """Handles real-time audio transcription using Deepgram"""

    def __init__(self, api_key: str, on_transcript: Optional[Callable] = None):
        """
        Initialize transcription service

        Args:
            api_key: Deepgram API key
            on_transcript: Callback function when transcript is received
        """
        self.api_key = api_key
        self.on_transcript = on_transcript
        self.deepgram = None
        self.connection = None
        self.is_active = False

        # Transcription buffer
        self.current_speaker = None
        self.transcript_buffer = []

    async def start(self):
        """Start the transcription service"""
        try:
            # Initialize Deepgram client
            config = DeepgramClientOptions(
                options={"keepalive": "true"}
            )
            self.deepgram = DeepgramClient(self.api_key, config)

            # Create websocket connection
            self.connection = self.deepgram.listen.asynclive.v("1")

            # Set up event handlers
            self.connection.on(LiveTranscriptionEvents.Transcript, self._on_message)
            self.connection.on(LiveTranscriptionEvents.Error, self._on_error)
            self.connection.on(LiveTranscriptionEvents.Close, self._on_close)

            # Configure transcription options
            options = LiveOptions(
                model="nova-2",
                language="en-US",
                smart_format=True,
                encoding="linear16",
                sample_rate=16000,
                channels=1,
                punctuate=True,
                interim_results=False,
                diarize=True,  # Enable speaker diarization
                utterance_end_ms=1000,
            )

            # Start connection
            if await self.connection.start(options):
                Logger.success("Transcription service started")
                self.is_active = True
                return True
            else:
                Logger.error("Failed to start transcription service")
                return False

        except Exception as e:
            Logger.error(f"Error starting transcription: {e}")
            return False

    async def _on_message(self, *args, **kwargs):
        """Handle incoming transcription messages"""
        try:
            result = kwargs.get('result')
            if not result:
                return

            # Extract transcript from result
            transcript = result.channel.alternatives[0].transcript

            if transcript and len(transcript.strip()) > 0:
                # Get speaker information if available
                speaker = "Unknown"
                if hasattr(result.channel.alternatives[0], 'words') and result.channel.alternatives[0].words:
                    first_word = result.channel.alternatives[0].words[0]
                    if hasattr(first_word, 'speaker'):
                        speaker = f"Speaker {first_word.speaker}"

                # Add to buffer
                self.transcript_buffer.append({
                    'speaker': speaker,
                    'text': transcript,
                    'timestamp': result.start if hasattr(result, 'start') else None
                })

                # Call callback if provided
                if self.on_transcript:
                    await self.on_transcript(speaker, transcript)

        except Exception as e:
            Logger.error(f"Error processing transcript: {e}")

    def _on_error(self, *args, **kwargs):
        """Handle transcription errors"""
        error = kwargs.get('error')
        Logger.error(f"Transcription error: {error}")

    def _on_close(self, *args, **kwargs):
        """Handle connection close"""
        Logger.info("Transcription connection closed")
        self.is_active = False

    async def send_audio(self, audio_data: bytes):
        """
        Send audio data for transcription

        Args:
            audio_data: Raw audio bytes
        """
        if self.connection and self.is_active:
            try:
                self.connection.send(audio_data)
            except Exception as e:
                Logger.error(f"Error sending audio: {e}")

    async def stop(self):
        """Stop the transcription service"""
        try:
            if self.connection:
                await self.connection.finish()
                Logger.info("Transcription service stopped")
                self.is_active = False

        except Exception as e:
            Logger.error(f"Error stopping transcription: {e}")

    def get_transcript(self) -> list:
        """Get the full transcript buffer"""
        return self.transcript_buffer

    def clear_transcript(self):
        """Clear the transcript buffer"""
        self.transcript_buffer = []
