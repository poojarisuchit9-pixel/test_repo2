"""
Interview Bot - AI-powered interview conductor with transcription
"""

__version__ = "1.0.0"
__author__ = "Interview Bot Team"

from src.bot import InterviewBot
from src.config import BotConfig, get_config
from src.interviewer import InterviewEngine
from src.transcriber import TranscriptionService
from src.meeting_client import MeetingClient

__all__ = [
    "InterviewBot",
    "BotConfig",
    "get_config",
    "InterviewEngine",
    "TranscriptionService",
    "MeetingClient",
]
