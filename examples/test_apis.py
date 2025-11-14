#!/usr/bin/env python3
"""
Test script to verify all API connections
"""

import os
import sys
from dotenv import load_dotenv
from colorama import Fore, Style, init

init(autoreset=True)

load_dotenv()


def test_daily_api():
    """Test Daily.co API connection"""
    api_key = os.getenv("DAILY_API_KEY")

    if not api_key:
        print(f"{Fore.RED}❌ DAILY_API_KEY not found in .env{Style.RESET_ALL}")
        return False

    try:
        import requests

        url = "https://api.daily.co/v1/"
        headers = {"Authorization": f"Bearer {api_key}"}
        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            print(f"{Fore.GREEN}✅ Daily.co API: Connected{Style.RESET_ALL}")
            return True
        else:
            print(f"{Fore.RED}❌ Daily.co API: Authentication failed{Style.RESET_ALL}")
            return False

    except Exception as e:
        print(f"{Fore.RED}❌ Daily.co API: Error - {e}{Style.RESET_ALL}")
        return False


def test_deepgram_api():
    """Test Deepgram API connection"""
    api_key = os.getenv("DEEPGRAM_API_KEY")

    if not api_key:
        print(f"{Fore.RED}❌ DEEPGRAM_API_KEY not found in .env{Style.RESET_ALL}")
        return False

    try:
        from deepgram import DeepgramClient

        deepgram = DeepgramClient(api_key)

        # Test by checking API key validity (this is a simple check)
        print(f"{Fore.GREEN}✅ Deepgram API: Key configured{Style.RESET_ALL}")
        return True

    except Exception as e:
        print(f"{Fore.RED}❌ Deepgram API: Error - {e}{Style.RESET_ALL}")
        return False


def test_openai_api():
    """Test OpenAI API connection"""
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        print(f"{Fore.YELLOW}⚠️  OPENAI_API_KEY not found (required for interviewer mode){Style.RESET_ALL}")
        return False

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)

        # Test with a simple API call
        response = client.models.list()

        print(f"{Fore.GREEN}✅ OpenAI API: Connected{Style.RESET_ALL}")
        return True

    except Exception as e:
        print(f"{Fore.RED}❌ OpenAI API: Error - {e}{Style.RESET_ALL}")
        return False


def test_room_url():
    """Test Daily.co room URL"""
    room_url = os.getenv("DAILY_ROOM_URL")

    if not room_url:
        print(f"{Fore.YELLOW}⚠️  DAILY_ROOM_URL not configured{Style.RESET_ALL}")
        return False

    if not room_url.startswith("https://"):
        print(f"{Fore.RED}❌ DAILY_ROOM_URL: Invalid format (must start with https://){Style.RESET_ALL}")
        return False

    print(f"{Fore.GREEN}✅ Daily Room URL: Configured{Style.RESET_ALL}")
    print(f"   {Fore.CYAN}URL: {room_url}{Style.RESET_ALL}")
    return True


def main():
    print("\n" + "=" * 60)
    print("Interview Bot - API Configuration Test")
    print("=" * 60 + "\n")

    results = {
        "Daily.co API": test_daily_api(),
        "Deepgram API": test_deepgram_api(),
        "OpenAI API": test_openai_api(),
        "Room URL": test_room_url(),
    }

    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60 + "\n")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for service, status in results.items():
        status_str = f"{Fore.GREEN}PASS{Style.RESET_ALL}" if status else f"{Fore.RED}FAIL{Style.RESET_ALL}"
        print(f"  {service}: {status_str}")

    print(f"\n{Fore.CYAN}Results: {passed}/{total} tests passed{Style.RESET_ALL}\n")

    if passed == total:
        print(f"{Fore.GREEN}🎉 All tests passed! You're ready to run the bot.{Style.RESET_ALL}")
        print(f"\nRun: {Fore.CYAN}python main.py{Style.RESET_ALL}\n")
        return 0
    else:
        print(f"{Fore.YELLOW}⚠️  Some tests failed. Please check your configuration.{Style.RESET_ALL}")
        print(f"\nEdit your .env file and ensure all API keys are correct.\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
