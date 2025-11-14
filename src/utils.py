"""
Utility functions for the Interview Bot
"""
import os
import json
from datetime import datetime
from typing import Dict, Any
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)


class Logger:
    """Simple logger with color-coded output"""

    @staticmethod
    def info(message: str):
        print(f"{Fore.BLUE}[INFO]{Style.RESET_ALL} {message}")

    @staticmethod
    def success(message: str):
        print(f"{Fore.GREEN}[SUCCESS]{Style.RESET_ALL} {message}")

    @staticmethod
    def warning(message: str):
        print(f"{Fore.YELLOW}[WARNING]{Style.RESET_ALL} {message}")

    @staticmethod
    def error(message: str):
        print(f"{Fore.RED}[ERROR]{Style.RESET_ALL} {message}")

    @staticmethod
    def bot(message: str):
        print(f"{Fore.MAGENTA}[BOT]{Style.RESET_ALL} {message}")

    @staticmethod
    def candidate(message: str):
        print(f"{Fore.CYAN}[CANDIDATE]{Style.RESET_ALL} {message}")


def save_transcript(transcript_data: Dict[str, Any], output_dir: str = 'transcripts'):
    """Save transcript to a JSON file"""
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"interview_{timestamp}.json"
    filepath = os.path.join(output_dir, filename)

    with open(filepath, 'w') as f:
        json.dump(transcript_data, f, indent=2)

    Logger.success(f"Transcript saved to {filepath}")
    return filepath


def format_duration(seconds: float) -> str:
    """Format duration in seconds to readable string"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    elif minutes > 0:
        return f"{minutes}m {secs}s"
    else:
        return f"{secs}s"


def create_session_summary(transcript_data: Dict[str, Any]) -> str:
    """Create a summary of the interview session"""
    summary = []
    summary.append("=" * 60)
    summary.append("INTERVIEW SESSION SUMMARY")
    summary.append("=" * 60)
    summary.append(f"Date: {transcript_data.get('date', 'N/A')}")
    summary.append(f"Candidate: {transcript_data.get('candidate_name', 'N/A')}")
    summary.append(f"Position: {transcript_data.get('position', 'N/A')}")
    summary.append(f"Duration: {format_duration(transcript_data.get('duration', 0))}")
    summary.append(f"Total Messages: {len(transcript_data.get('messages', []))}")
    summary.append("=" * 60)

    return "\n".join(summary)
