#!/usr/bin/env python3
"""
Interview Bot - Main Entry Point

This is the main entry point for the Interview Bot application.
It supports two modes:
1. Transcriber Mode: Passively transcribes meeting conversations
2. Interviewer Mode: Actively conducts interviews with intelligent questioning
"""

import asyncio
import argparse
import sys
from src.config import get_config, BotConfig
from src.bot import InterviewBot
from src.utils import Logger


def parse_arguments():
    """Parse command-line arguments"""
    parser = argparse.ArgumentParser(
        description="Interview Bot - AI-powered interview conductor with transcription",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run in interviewer mode (default)
  python main.py

  # Run in transcriber mode
  python main.py --mode transcriber

  # Specify custom room URL
  python main.py --room-url https://your-domain.daily.co/room-name

  # Run technical interview
  python main.py --interview-type technical --position "Senior Engineer"

  # Run behavioral interview
  python main.py --mode interviewer --interview-type behavioral

For more information, see README.md
        """
    )

    parser.add_argument(
        "--mode",
        type=str,
        choices=["transcriber", "interviewer"],
        help="Bot mode: 'transcriber' (passive) or 'interviewer' (active)"
    )

    parser.add_argument(
        "--room-url",
        type=str,
        help="Daily.co room URL to join"
    )

    parser.add_argument(
        "--interview-type",
        type=str,
        choices=["technical", "behavioral", "general"],
        help="Type of interview to conduct"
    )

    parser.add_argument(
        "--position",
        type=str,
        help="Position/role being interviewed for"
    )

    parser.add_argument(
        "--candidate-name",
        type=str,
        help="Name of the candidate"
    )

    parser.add_argument(
        "--bot-name",
        type=str,
        help="Display name for the bot in the meeting"
    )

    return parser.parse_args()


async def main():
    """Main application entry point"""
    try:
        # Parse arguments
        args = parse_arguments()

        # Load configuration
        config = get_config()

        # Override config with command-line arguments
        if args.mode:
            config.bot_mode = args.mode
        if args.room_url:
            config.daily_room_url = args.room_url
        if args.interview_type:
            config.interview_type = args.interview_type
        if args.position:
            config.position = args.position
        if args.candidate_name:
            config.candidate_name = args.candidate_name
        if args.bot_name:
            config.bot_name = args.bot_name

        # Display configuration
        print("\n" + "=" * 60)
        print("INTERVIEW BOT CONFIGURATION")
        print("=" * 60)
        print(f"Mode: {config.bot_mode.upper()}")
        print(f"Room URL: {config.daily_room_url}")
        print(f"Bot Name: {config.bot_name}")

        if config.bot_mode == "interviewer":
            print(f"Interview Type: {config.interview_type}")
            print(f"Position: {config.position}")
            print(f"Candidate: {config.candidate_name}")

        print("=" * 60 + "\n")

        # Validate configuration
        config.validate_config()

        # Create and initialize bot
        bot = InterviewBot(config)
        await bot.initialize()

        # Start bot
        Logger.info("Starting bot... Press Ctrl+C to stop")
        await bot.start()

    except KeyboardInterrupt:
        Logger.info("\nShutting down gracefully...")
        sys.exit(0)

    except Exception as e:
        Logger.error(f"Application error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
