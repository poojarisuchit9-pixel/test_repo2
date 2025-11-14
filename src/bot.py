"""
Main Interview Bot with dual modes: Transcriber and Interviewer
"""
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any
from src.config import BotConfig
from src.meeting_client import MeetingClient
from src.transcriber import TranscriptionService
from src.interviewer import InterviewEngine
from src.utils import Logger, save_transcript, create_session_summary


class InterviewBot:
    """
    Interview Bot with two modes:
    1. Transcriber Mode: Only transcribes the meeting
    2. Interviewer Mode: Actively conducts interview with intelligent questioning
    """

    def __init__(self, config: BotConfig):
        """
        Initialize the Interview Bot

        Args:
            config: Bot configuration
        """
        self.config = config
        self.mode = config.bot_mode

        # Initialize components
        self.meeting_client: Optional[MeetingClient] = None
        self.transcription_service: Optional[TranscriptionService] = None
        self.interview_engine: Optional[InterviewEngine] = None

        # Session state
        self.is_running = False
        self.session_start_time = None
        self.session_data = {
            "mode": self.mode,
            "candidate_name": config.candidate_name,
            "position": config.position,
            "date": None,
            "duration": 0,
            "messages": [],
            "transcript": []
        }

        # Response tracking for interviewer mode
        self.waiting_for_response = False
        self.current_response_buffer = []
        self.silence_duration = 0
        self.last_transcript_time = None

    async def initialize(self):
        """Initialize all bot components"""
        Logger.info(f"Initializing Interview Bot in {self.mode.upper()} mode...")

        # Initialize meeting client
        self.meeting_client = MeetingClient(
            room_url=self.config.daily_room_url,
            on_audio=self._handle_audio,
            on_participant_joined=self._handle_participant_joined,
            on_participant_left=self._handle_participant_left
        )

        # Initialize transcription service
        self.transcription_service = TranscriptionService(
            api_key=self.config.deepgram_api_key,
            on_transcript=self._handle_transcript
        )

        # Initialize interview engine if in interviewer mode
        if self.mode == "interviewer":
            self.interview_engine = InterviewEngine(
                api_key=self.config.openai_api_key,
                model=self.config.openai_model,
                interview_type=self.config.interview_type,
                position=self.config.position,
                candidate_name=self.config.candidate_name
            )

        Logger.success("Bot initialized successfully")

    async def start(self):
        """Start the interview bot"""
        try:
            Logger.info("Starting Interview Bot...")
            self.session_start_time = datetime.now()
            self.session_data["date"] = self.session_start_time.isoformat()

            # Start transcription service
            if not await self.transcription_service.start():
                Logger.error("Failed to start transcription service")
                return False

            # Join meeting
            if not await self.meeting_client.join_meeting(self.config.bot_name):
                Logger.error("Failed to join meeting")
                return False

            self.is_running = True

            # Start appropriate mode
            if self.mode == "transcriber":
                await self._run_transcriber_mode()
            else:
                await self._run_interviewer_mode()

            return True

        except Exception as e:
            Logger.error(f"Error starting bot: {e}")
            return False

    async def _run_transcriber_mode(self):
        """Run in transcriber mode (passive transcription only)"""
        Logger.success("Running in TRANSCRIBER mode - will transcribe conversation")

        try:
            # Wait for meeting to end
            while self.is_running:
                await asyncio.sleep(1)

                # Check if meeting is still active
                if self.meeting_client.get_participant_count() == 0:
                    Logger.info("No participants remaining, ending session...")
                    await self.stop()

        except KeyboardInterrupt:
            Logger.info("Transcriber mode interrupted")
            await self.stop()

    async def _run_interviewer_mode(self):
        """Run in interviewer mode (active questioning + transcription)"""
        Logger.success("Running in INTERVIEWER mode - will conduct interview")

        try:
            # Wait for participants to join
            Logger.info("Waiting for candidate to join...")
            while self.meeting_client.get_participant_count() == 0:
                await asyncio.sleep(1)

            Logger.success("Candidate joined! Starting interview...")
            await asyncio.sleep(2)  # Brief pause before starting

            # Start interview loop
            while self.is_running:
                # Get next question
                question = await self.interview_engine.get_next_question()

                if not question:
                    Logger.info("Interview complete!")
                    await self._conclude_interview()
                    break

                # Ask the question
                await self._ask_question(question)

                # Wait for response
                await self._wait_for_response()

                # Brief pause between questions
                await asyncio.sleep(2)

        except KeyboardInterrupt:
            Logger.info("Interview interrupted")
            await self.stop()

    async def _ask_question(self, question: str):
        """
        Ask a question in the interview

        Args:
            question: Question text
        """
        Logger.bot(f"Asking: {question}")

        # Record question
        self.session_data["messages"].append({
            "type": "question",
            "speaker": self.config.bot_name,
            "text": question,
            "timestamp": datetime.now().isoformat()
        })

        # Speak the question (via TTS - placeholder for now)
        await self.meeting_client.speak(question)

        # Mark that we're waiting for response
        self.waiting_for_response = True
        self.current_response_buffer = []
        self.last_transcript_time = datetime.now()

    async def _wait_for_response(self, timeout: float = 120.0):
        """
        Wait for candidate's response

        Args:
            timeout: Maximum time to wait in seconds
        """
        start_time = datetime.now()

        while self.waiting_for_response:
            await asyncio.sleep(0.5)

            # Check timeout
            elapsed = (datetime.now() - start_time).total_seconds()
            if elapsed > timeout:
                Logger.warning("Response timeout - moving to next question")
                self.waiting_for_response = False
                break

            # Check for silence (response complete)
            if self.last_transcript_time:
                silence = (datetime.now() - self.last_transcript_time).total_seconds()
                if silence > 3.0 and self.current_response_buffer:
                    # Response is complete
                    await self._process_response()
                    self.waiting_for_response = False
                    break

    async def _process_response(self):
        """Process candidate's complete response"""
        if not self.current_response_buffer:
            Logger.warning("No response received")
            return

        # Combine response parts
        full_response = " ".join(self.current_response_buffer)
        Logger.candidate(f"Response: {full_response}")

        # Record response
        self.session_data["messages"].append({
            "type": "response",
            "speaker": self.config.candidate_name,
            "text": full_response,
            "timestamp": datetime.now().isoformat()
        })

        # Let interview engine process response
        self.interview_engine.record_response(full_response)

        # Optionally analyze response
        analysis = await self.interview_engine.analyze_response(full_response)
        Logger.info(f"Response quality: {analysis.get('completeness', 0)}/10")

    async def _handle_audio(self, audio_data: bytes):
        """
        Handle incoming audio data from meeting

        Args:
            audio_data: Raw audio bytes
        """
        # Forward to transcription service
        if self.transcription_service and self.transcription_service.is_active:
            await self.transcription_service.send_audio(audio_data)

    async def _handle_transcript(self, speaker: str, text: str):
        """
        Handle incoming transcript

        Args:
            speaker: Speaker identifier
            text: Transcribed text
        """
        timestamp = datetime.now().isoformat()

        # Add to session transcript
        self.session_data["transcript"].append({
            "speaker": speaker,
            "text": text,
            "timestamp": timestamp
        })

        # Display transcript
        if speaker != self.config.bot_name:  # Don't show bot's own speech
            Logger.candidate(f"[{speaker}]: {text}")

        # If in interviewer mode and waiting for response, collect it
        if self.mode == "interviewer" and self.waiting_for_response:
            if speaker != self.config.bot_name:  # Not the bot speaking
                self.current_response_buffer.append(text)
                self.last_transcript_time = datetime.now()

    async def _handle_participant_joined(self, participant: Dict[str, Any]):
        """Handle participant joining"""
        name = participant.get("user_name", "Unknown")
        Logger.info(f"Participant joined: {name}")

    async def _handle_participant_left(self, participant: Dict[str, Any]):
        """Handle participant leaving"""
        name = participant.get("user_name", "Unknown")
        Logger.info(f"Participant left: {name}")

        # If in interviewer mode and candidate left, end interview
        if self.mode == "interviewer" and self.meeting_client.get_participant_count() == 0:
            Logger.info("Candidate left - ending interview")
            await self.stop()

    async def _conclude_interview(self):
        """Conclude the interview and generate summary"""
        Logger.info("Concluding interview...")

        # Generate summary
        if self.interview_engine:
            Logger.info("Generating interview summary...")
            summary = await self.interview_engine.generate_interview_summary()

            self.session_data["summary"] = summary

            # Display summary
            print("\n" + "=" * 60)
            print("INTERVIEW SUMMARY")
            print("=" * 60)
            print(summary)
            print("=" * 60 + "\n")

        await self.stop()

    async def stop(self):
        """Stop the bot and save session data"""
        if not self.is_running:
            return

        Logger.info("Stopping Interview Bot...")
        self.is_running = False

        # Calculate session duration
        if self.session_start_time:
            duration = (datetime.now() - self.session_start_time).total_seconds()
            self.session_data["duration"] = duration

        # Stop transcription
        if self.transcription_service:
            await self.transcription_service.stop()

        # Leave meeting
        if self.meeting_client:
            await self.meeting_client.leave_meeting()

        # Save transcript if enabled
        if self.config.save_transcript:
            filepath = save_transcript(
                self.session_data,
                self.config.transcript_dir
            )

            # Print session summary
            print("\n" + create_session_summary(self.session_data))

        Logger.success("Interview Bot stopped successfully")

    def get_session_data(self) -> Dict[str, Any]:
        """Get current session data"""
        return self.session_data
