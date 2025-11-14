#!/usr/bin/env python3
"""
Example script to analyze saved interview transcripts
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path


def load_transcript(filepath: str) -> dict:
    """Load a transcript JSON file"""
    with open(filepath, 'r') as f:
        return json.load(f)


def analyze_transcript(transcript_data: dict):
    """Analyze a transcript and generate statistics"""
    analysis = {
        "basic_info": {
            "mode": transcript_data.get("mode"),
            "candidate": transcript_data.get("candidate_name"),
            "position": transcript_data.get("position"),
            "date": transcript_data.get("date"),
            "duration_seconds": transcript_data.get("duration", 0),
            "duration_formatted": format_duration(transcript_data.get("duration", 0))
        },
        "statistics": {
            "total_messages": len(transcript_data.get("messages", [])),
            "questions_asked": len([m for m in transcript_data.get("messages", [])
                                   if m.get("type") == "question"]),
            "responses_given": len([m for m in transcript_data.get("messages", [])
                                   if m.get("type") == "response"]),
            "total_words": sum(len(m.get("text", "").split())
                             for m in transcript_data.get("messages", [])),
        },
        "timing": {
            "avg_response_length": 0,
            "longest_response": "",
            "shortest_response": ""
        }
    }

    # Calculate response statistics
    responses = [m for m in transcript_data.get("messages", [])
                if m.get("type") == "response"]

    if responses:
        response_lengths = [len(r.get("text", "").split()) for r in responses]
        analysis["timing"]["avg_response_length"] = sum(response_lengths) / len(response_lengths)

        longest_idx = response_lengths.index(max(response_lengths))
        shortest_idx = response_lengths.index(min(response_lengths))

        analysis["timing"]["longest_response"] = responses[longest_idx].get("text", "")[:100] + "..."
        analysis["timing"]["shortest_response"] = responses[shortest_idx].get("text", "")[:100] + "..."

    return analysis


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


def print_analysis(analysis: dict):
    """Print formatted analysis"""
    print("\n" + "=" * 70)
    print("TRANSCRIPT ANALYSIS")
    print("=" * 70)

    # Basic Info
    print("\n📋 BASIC INFORMATION")
    print("-" * 70)
    for key, value in analysis["basic_info"].items():
        print(f"  {key.replace('_', ' ').title()}: {value}")

    # Statistics
    print("\n📊 STATISTICS")
    print("-" * 70)
    for key, value in analysis["statistics"].items():
        print(f"  {key.replace('_', ' ').title()}: {value}")

    # Timing
    print("\n⏱️  TIMING ANALYSIS")
    print("-" * 70)
    print(f"  Average Response Length: {analysis['timing']['avg_response_length']:.1f} words")
    print(f"  Longest Response: {analysis['timing']['longest_response']}")
    print(f"  Shortest Response: {analysis['timing']['shortest_response']}")

    print("\n" + "=" * 70 + "\n")


def list_transcripts(directory: str = "transcripts"):
    """List all available transcripts"""
    if not os.path.exists(directory):
        print(f"No transcripts directory found at: {directory}")
        return []

    transcripts = sorted(Path(directory).glob("interview_*.json"), reverse=True)
    return transcripts


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Analyze interview transcripts")
    parser.add_argument("--file", help="Path to specific transcript file")
    parser.add_argument("--list", action="store_true", help="List all transcripts")
    parser.add_argument("--latest", action="store_true", help="Analyze latest transcript")
    parser.add_argument("--dir", default="transcripts", help="Transcripts directory")

    args = parser.parse_args()

    if args.list:
        transcripts = list_transcripts(args.dir)
        print(f"\n📁 Found {len(transcripts)} transcripts:\n")
        for i, t in enumerate(transcripts, 1):
            print(f"  {i}. {t.name}")
        print()
        return

    transcript_file = None

    if args.file:
        transcript_file = args.file
    elif args.latest:
        transcripts = list_transcripts(args.dir)
        if not transcripts:
            print("No transcripts found")
            return
        transcript_file = str(transcripts[0])
    else:
        # Interactive selection
        transcripts = list_transcripts(args.dir)
        if not transcripts:
            print("No transcripts found")
            return

        print(f"\nAvailable transcripts:")
        for i, t in enumerate(transcripts, 1):
            print(f"  {i}. {t.name}")

        choice = input("\nSelect transcript number (or 'q' to quit): ")
        if choice.lower() == 'q':
            return

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(transcripts):
                transcript_file = str(transcripts[idx])
            else:
                print("Invalid selection")
                return
        except ValueError:
            print("Invalid input")
            return

    if not transcript_file or not os.path.exists(transcript_file):
        print(f"Transcript file not found: {transcript_file}")
        return

    # Load and analyze
    print(f"\nAnalyzing: {transcript_file}")
    transcript_data = load_transcript(transcript_file)
    analysis = analyze_transcript(transcript_data)
    print_analysis(analysis)

    # Print summary if available
    if "summary" in transcript_data:
        print("\n📝 INTERVIEW SUMMARY")
        print("=" * 70)
        print(transcript_data["summary"])
        print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
