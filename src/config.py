"""
Configuration management for the Interview Bot
"""
import os
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()


class BotConfig(BaseModel):
    """Configuration for the Interview Bot"""

    # Daily.co settings
    daily_api_key: str = Field(default_factory=lambda: os.getenv('DAILY_API_KEY', ''))
    daily_room_url: str = Field(default_factory=lambda: os.getenv('DAILY_ROOM_URL', ''))

    # Deepgram settings
    deepgram_api_key: str = Field(default_factory=lambda: os.getenv('DEEPGRAM_API_KEY', ''))

    # OpenAI settings
    openai_api_key: str = Field(default_factory=lambda: os.getenv('OPENAI_API_KEY', ''))
    openai_model: str = Field(default_factory=lambda: os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview'))

    # Bot settings
    bot_name: str = Field(default_factory=lambda: os.getenv('BOT_NAME', 'InterviewBot'))
    bot_mode: Literal['transcriber', 'interviewer'] = Field(
        default_factory=lambda: os.getenv('BOT_MODE', 'interviewer')
    )

    # Interview settings
    interview_type: str = Field(default_factory=lambda: os.getenv('INTERVIEW_TYPE', 'technical'))
    candidate_name: str = Field(default_factory=lambda: os.getenv('CANDIDATE_NAME', 'Candidate'))
    position: str = Field(default_factory=lambda: os.getenv('POSITION', 'Software Engineer'))

    # Output settings
    save_transcript: bool = True
    transcript_dir: str = 'transcripts'

    def validate_config(self) -> bool:
        """Validate that required configuration is present"""
        required_fields = {
            'daily_api_key': self.daily_api_key,
            'daily_room_url': self.daily_room_url,
            'deepgram_api_key': self.deepgram_api_key,
        }

        if self.bot_mode == 'interviewer':
            required_fields['openai_api_key'] = self.openai_api_key

        missing = [k for k, v in required_fields.items() if not v]

        if missing:
            raise ValueError(f"Missing required configuration: {', '.join(missing)}")

        return True


def get_config() -> BotConfig:
    """Get and validate bot configuration"""
    config = BotConfig()
    config.validate_config()
    return config
