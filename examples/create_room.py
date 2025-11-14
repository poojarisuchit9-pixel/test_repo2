#!/usr/bin/env python3
"""
Example script to create a Daily.co room for interviews
"""

import requests
import os
from dotenv import load_dotenv

load_dotenv()


def create_daily_room(
    api_key: str,
    room_name: str = None,
    privacy: str = "private",
    exp_time: int = None
):
    """
    Create a Daily.co room

    Args:
        api_key: Daily.co API key
        room_name: Optional custom room name (will be auto-generated if not provided)
        privacy: Room privacy setting ('public' or 'private')
        exp_time: Room expiration time in seconds (None for permanent)

    Returns:
        dict: Room information including URL
    """
    url = "https://api.daily.co/v1/rooms"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "privacy": privacy,
        "properties": {
            "enable_chat": True,
            "enable_screenshare": True,
            "start_video_off": False,
            "start_audio_off": False,
            "enable_recording": "cloud",  # Enable cloud recording
            "enable_transcription": True,
            "max_participants": 10
        }
    }

    if room_name:
        data["name"] = room_name

    if exp_time:
        data["properties"]["exp"] = exp_time

    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"Failed to create room: {response.text}")


def list_rooms(api_key: str):
    """
    List all existing Daily.co rooms

    Args:
        api_key: Daily.co API key

    Returns:
        list: List of room information
    """
    url = "https://api.daily.co/v1/rooms"
    headers = {
        "Authorization": f"Bearer {api_key}",
    }

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"Failed to list rooms: {response.text}")


def delete_room(api_key: str, room_name: str):
    """
    Delete a Daily.co room

    Args:
        api_key: Daily.co API key
        room_name: Name of the room to delete
    """
    url = f"https://api.daily.co/v1/rooms/{room_name}"
    headers = {
        "Authorization": f"Bearer {api_key}",
    }

    response = requests.delete(url, headers=headers)

    if response.status_code == 200:
        return {"success": True, "message": f"Room {room_name} deleted"}
    else:
        raise Exception(f"Failed to delete room: {response.text}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Manage Daily.co rooms")
    parser.add_argument("action", choices=["create", "list", "delete"],
                       help="Action to perform")
    parser.add_argument("--name", help="Room name (for create/delete)")
    parser.add_argument("--privacy", choices=["public", "private"],
                       default="private", help="Room privacy (for create)")

    args = parser.parse_args()

    api_key = os.getenv("DAILY_API_KEY")
    if not api_key:
        print("Error: DAILY_API_KEY not found in environment")
        exit(1)

    try:
        if args.action == "create":
            room_info = create_daily_room(api_key, args.name, args.privacy)
            print(f"✅ Room created successfully!")
            print(f"   Name: {room_info['name']}")
            print(f"   URL: {room_info['url']}")
            print(f"   Privacy: {room_info['privacy']}")

        elif args.action == "list":
            rooms = list_rooms(api_key)
            print(f"📋 Found {len(rooms.get('data', []))} rooms:")
            for room in rooms.get('data', []):
                print(f"   - {room['name']}: {room['url']}")

        elif args.action == "delete":
            if not args.name:
                print("Error: --name required for delete action")
                exit(1)
            result = delete_room(api_key, args.name)
            print(f"✅ {result['message']}")

    except Exception as e:
        print(f"❌ Error: {e}")
        exit(1)
