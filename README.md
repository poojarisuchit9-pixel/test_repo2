# Interview Bot - AI-Powered Interview Conductor

A sophisticated AI-powered bot that can join video meetings, conduct intelligent interviews, and provide real-time transcription. The bot features two distinct modes to suit different use cases.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Modes](#modes)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Integration](#api-integration)
- [Advanced Features](#advanced-features)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## Features

### Core Capabilities

- **Meeting Integration**: Seamlessly joins video calls via Daily.co
- **Real-time Transcription**: High-accuracy speech-to-text using Deepgram
- **Intelligent Questioning**: AI-powered question generation with GPT-4
- **Smart Follow-ups**: Context-aware follow-up questions based on candidate responses
- **Dual Modes**: Transcriber (passive) and Interviewer (active) modes
- **Interview Analysis**: Automatic response quality assessment
- **Session Recording**: Complete transcript and session data export
- **Speaker Diarization**: Identifies and tracks different speakers

### Interview Intelligence

- **Dynamic Question Flow**: Adapts questions based on conversation context
- **Response Analysis**: Evaluates completeness and relevance of answers
- **Topic Transitions**: Intelligently moves between interview topics
- **Interview Summary**: Generates comprehensive post-interview analysis
- **Multiple Interview Types**: Technical, behavioral, and general interviews

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                     Interview Bot                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────┐  │
│  │   Meeting    │  │Transcription │  │    Interview    │  │
│  │   Client     │  │   Service    │  │     Engine      │  │
│  │  (Daily.co)  │  │  (Deepgram)  │  │   (OpenAI)      │  │
│  └──────────────┘  └──────────────┘  └─────────────────┘  │
│         │                  │                   │           │
│         └──────────────────┴───────────────────┘           │
│                            │                               │
│                     ┌──────▼──────┐                        │
│                     │   Bot Core  │                        │
│                     └─────────────┘                        │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Audio Input**: Meeting client receives audio from participants
2. **Transcription**: Audio is sent to Deepgram for real-time transcription
3. **Analysis**: Transcribed text is analyzed by the interview engine
4. **Question Generation**: AI generates intelligent follow-up questions
5. **Response**: Bot speaks questions back through the meeting

## Modes

### 1. Transcriber Mode

**Purpose**: Passively transcribe meeting conversations without intervention.

**Use Cases**:
- Recording meetings for documentation
- Creating searchable transcripts
- Capturing interview discussions conducted by humans
- Legal/compliance recording requirements

**Features**:
- Real-time speech-to-text transcription
- Speaker identification
- Timestamped transcript
- Automatic session recording
- Silent operation (no bot interaction)

### 2. Interviewer Mode

**Purpose**: Actively conduct interviews with intelligent questioning and analysis.

**Use Cases**:
- Automated candidate screening
- Structured interview processes
- Consistency in interview questions
- Scalable interview operations
- Remote/asynchronous interviews

**Features**:
- AI-generated interview questions
- Context-aware follow-up questions
- Response quality analysis
- Adaptive interview flow
- Comprehensive interview summary
- Multiple interview types (technical, behavioral, general)

## Prerequisites

### Required Services

1. **Daily.co Account** (for video meeting integration)
   - Sign up at https://www.daily.co
   - Create a room or use the API to create rooms dynamically
   - Get your API key from the dashboard

2. **Deepgram Account** (for transcription)
   - Sign up at https://www.deepgram.com
   - Get your API key from the console
   - Ensure you have sufficient credits/quota

3. **OpenAI Account** (for interviewer mode only)
   - Sign up at https://platform.openai.com
   - Get your API key
   - Ensure you have access to GPT-4 (recommended) or GPT-3.5

### System Requirements

- Python 3.8 or higher
- Internet connection (for API calls)
- Microphone access (if running locally with audio input)
- Sufficient bandwidth for real-time audio processing

## Installation

### Step 1: Clone the Repository

```bash
git clone <your-repo-url>
cd test_repo2
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv

# On Linux/Mac
source venv/bin/activate

# On Windows
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your API keys and configuration
nano .env  # or use your preferred editor
```

## Configuration

### Environment Variables

Create a `.env` file with the following variables:

```bash
# Daily.co Configuration
DAILY_API_KEY=your_daily_api_key_here
DAILY_ROOM_URL=https://your-domain.daily.co/your-room

# Deepgram Configuration
DEEPGRAM_API_KEY=your_deepgram_api_key_here

# OpenAI Configuration (required for interviewer mode)
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4-turbo-preview

# Bot Configuration
BOT_NAME=InterviewBot
BOT_MODE=interviewer  # Options: 'transcriber' or 'interviewer'

# Interview Configuration (for interviewer mode)
INTERVIEW_TYPE=technical  # Options: 'technical', 'behavioral', 'general'
CANDIDATE_NAME=Candidate
POSITION=Software Engineer
```

### Configuration Options

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `DAILY_API_KEY` | Daily.co API key | Yes | - |
| `DAILY_ROOM_URL` | Meeting room URL | Yes | - |
| `DEEPGRAM_API_KEY` | Deepgram API key | Yes | - |
| `OPENAI_API_KEY` | OpenAI API key | Interviewer mode only | - |
| `OPENAI_MODEL` | GPT model to use | No | gpt-4-turbo-preview |
| `BOT_NAME` | Display name in meeting | No | InterviewBot |
| `BOT_MODE` | Bot operation mode | No | interviewer |
| `INTERVIEW_TYPE` | Type of interview | No | technical |
| `CANDIDATE_NAME` | Candidate's name | No | Candidate |
| `POSITION` | Job position | No | Software Engineer |

## Usage

### Basic Usage

#### Run in Interviewer Mode (Default)

```bash
python main.py
```

#### Run in Transcriber Mode

```bash
python main.py --mode transcriber
```

### Advanced Usage

#### Custom Interview Configuration

```bash
# Technical interview for Senior Engineer position
python main.py \
  --mode interviewer \
  --interview-type technical \
  --position "Senior Software Engineer" \
  --candidate-name "John Doe"

# Behavioral interview
python main.py \
  --mode interviewer \
  --interview-type behavioral \
  --position "Product Manager"

# General interview
python main.py \
  --interview-type general \
  --position "Marketing Director"
```

#### Custom Room URL

```bash
python main.py --room-url https://mydomain.daily.co/interview-room-123
```

#### Custom Bot Name

```bash
python main.py --bot-name "TechRecruiter" --mode interviewer
```

### Command-Line Arguments

```bash
python main.py --help
```

Available arguments:
- `--mode {transcriber,interviewer}`: Bot operation mode
- `--room-url URL`: Daily.co room URL to join
- `--interview-type {technical,behavioral,general}`: Interview type
- `--position POSITION`: Job position/role
- `--candidate-name NAME`: Candidate's name
- `--bot-name NAME`: Bot display name

### Workflow Examples

#### Example 1: Automated Technical Screening

```bash
# 1. Start the bot in interviewer mode
python main.py \
  --mode interviewer \
  --interview-type technical \
  --position "Full Stack Developer" \
  --candidate-name "Jane Smith"

# 2. Send meeting link to candidate
# 3. Bot conducts interview automatically
# 4. Review transcript and summary in transcripts/ folder
```

#### Example 2: Meeting Transcription

```bash
# 1. Start the bot in transcriber mode
python main.py --mode transcriber

# 2. Conduct your meeting normally
# 3. Bot silently transcribes
# 4. Review transcript after meeting
```

## API Integration

### Creating Rooms Programmatically

```python
import requests

def create_daily_room(api_key: str, room_name: str = None):
    """Create a Daily.co room"""
    url = "https://api.daily.co/v1/rooms"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "name": room_name,
        "privacy": "private",
        "properties": {
            "enable_chat": True,
            "enable_screenshare": True,
            "start_video_off": False,
            "start_audio_off": False
        }
    }

    response = requests.post(url, headers=headers, json=data)
    return response.json()

# Usage
room_info = create_daily_room("your_api_key", "interview-room-001")
print(f"Room URL: {room_info['url']}")
```

### Using the Bot as a Library

```python
import asyncio
from src.config import BotConfig
from src.bot import InterviewBot

async def run_interview():
    # Configure bot
    config = BotConfig(
        daily_api_key="your_daily_key",
        daily_room_url="https://your-domain.daily.co/room",
        deepgram_api_key="your_deepgram_key",
        openai_api_key="your_openai_key",
        bot_mode="interviewer",
        interview_type="technical",
        position="Software Engineer",
        candidate_name="John Doe"
    )

    # Create and start bot
    bot = InterviewBot(config)
    await bot.initialize()
    await bot.start()

    # Get session data
    session_data = bot.get_session_data()
    print(f"Conducted {len(session_data['messages'])} exchanges")

# Run
asyncio.run(run_interview())
```

## Advanced Features

### Custom Question Banks

Modify `src/interviewer.py` to add custom question sets:

```python
def _get_initial_questions(self) -> List[str]:
    """Get initial questions based on interview type"""
    questions = {
        "technical": [
            "Tell me about your experience with distributed systems.",
            "How do you approach system design?",
            # Add more questions...
        ],
        "custom_type": [
            "Your custom questions here...",
        ]
    }
    return questions.get(self.interview_type, questions["general"])
```

### Response Analysis Customization

Adjust analysis parameters in `src/interviewer.py`:

```python
async def analyze_response(self, response: str) -> Dict[str, Any]:
    # Customize the analysis prompt
    prompt = f"""
    Analyze this response focusing on:
    - Technical depth
    - Problem-solving approach
    - Communication clarity

    Response: {response}
    """
    # ... rest of implementation
```

### Integration with ATS Systems

```python
# Example: Send interview summary to ATS
import requests

def send_to_ats(session_data: dict):
    ats_api_url = "https://your-ats.com/api/interviews"

    payload = {
        "candidate_name": session_data["candidate_name"],
        "position": session_data["position"],
        "transcript": session_data["transcript"],
        "summary": session_data.get("summary"),
        "duration": session_data["duration"]
    }

    requests.post(ats_api_url, json=payload, headers={
        "Authorization": "Bearer YOUR_ATS_TOKEN"
    })
```

## Project Structure

```
test_repo2/
├── main.py                 # Entry point
├── requirements.txt        # Python dependencies
├── .env.example           # Example environment configuration
├── .gitignore            # Git ignore rules
├── README.md             # This file
│
├── src/                  # Source code
│   ├── __init__.py
│   ├── bot.py           # Main bot orchestrator
│   ├── config.py        # Configuration management
│   ├── meeting_client.py # Daily.co integration
│   ├── transcriber.py    # Deepgram transcription
│   ├── interviewer.py    # Interview engine (OpenAI)
│   └── utils.py         # Utility functions
│
└── transcripts/         # Generated transcripts (created at runtime)
    └── interview_YYYYMMDD_HHMMSS.json
```

### Key Components

#### `main.py`
Entry point that handles:
- Command-line argument parsing
- Configuration loading
- Bot initialization and startup

#### `src/bot.py`
Main orchestrator that:
- Manages both transcriber and interviewer modes
- Coordinates between meeting, transcription, and interview services
- Handles session state and data recording

#### `src/meeting_client.py`
Daily.co integration:
- Joins video meetings
- Manages audio streams
- Tracks participants

#### `src/transcriber.py`
Deepgram integration:
- Real-time audio transcription
- Speaker diarization
- Transcript buffering

#### `src/interviewer.py`
Interview engine:
- AI-powered question generation
- Response analysis
- Follow-up question logic
- Interview summary generation

#### `src/config.py`
Configuration management:
- Environment variable loading
- Configuration validation
- Settings structure

#### `src/utils.py`
Utility functions:
- Logging with colors
- Transcript saving
- Session summary formatting

## Output Format

### Transcript JSON Structure

```json
{
  "mode": "interviewer",
  "candidate_name": "John Doe",
  "position": "Software Engineer",
  "date": "2024-01-15T10:30:00",
  "duration": 1805.5,
  "messages": [
    {
      "type": "question",
      "speaker": "InterviewBot",
      "text": "Can you tell me about your experience with Python?",
      "timestamp": "2024-01-15T10:30:15"
    },
    {
      "type": "response",
      "speaker": "John Doe",
      "text": "I have 5 years of experience with Python...",
      "timestamp": "2024-01-15T10:30:45"
    }
  ],
  "transcript": [
    {
      "speaker": "Speaker 0",
      "text": "I have 5 years of experience with Python...",
      "timestamp": "2024-01-15T10:30:45"
    }
  ],
  "summary": "Overall Assessment: Strong candidate with solid technical background..."
}
```

## Troubleshooting

### Common Issues

#### 1. Bot Can't Join Meeting

**Problem**: `Failed to join meeting` error

**Solutions**:
- Verify `DAILY_ROOM_URL` is correct and accessible
- Check if Daily.co API key is valid
- Ensure the room exists and is not expired
- Verify network connectivity

#### 2. Transcription Not Working

**Problem**: No transcripts being generated

**Solutions**:
- Verify Deepgram API key is valid
- Check Deepgram account has sufficient credits
- Ensure audio is being received (check meeting audio settings)
- Verify network connection to Deepgram servers

#### 3. Interview Questions Not Generated

**Problem**: Bot asks questions but no intelligent follow-ups

**Solutions**:
- Verify OpenAI API key is valid
- Check OpenAI account has sufficient credits
- Ensure you have access to the specified model (GPT-4)
- Review OpenAI API rate limits

#### 4. Audio Quality Issues

**Problem**: Poor transcription accuracy

**Solutions**:
- Ensure participants have good microphones
- Reduce background noise
- Check internet bandwidth
- Consider using lower latency settings

#### 5. Installation Issues

**Problem**: Dependency installation fails

**Solutions**:
```bash
# Upgrade pip first
pip install --upgrade pip

# Install with verbose output
pip install -r requirements.txt -v

# Try installing problematic packages individually
pip install daily-python deepgram-sdk openai
```

### Debug Mode

Enable detailed logging by modifying `src/utils.py`:

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Getting Help

If you encounter issues:

1. Check the logs for detailed error messages
2. Verify all API keys are correct and have sufficient quota
3. Test each service independently (Daily.co, Deepgram, OpenAI)
4. Review the transcripts folder for partial outputs
5. Check network connectivity and firewall settings

## Best Practices

### For Transcriber Mode

1. **Audio Quality**: Ensure participants use good quality microphones
2. **Background Noise**: Minimize background noise for better accuracy
3. **Speaker Identification**: Introduce speakers at the beginning for better diarization
4. **Session Length**: Monitor for long sessions (>2 hours) and consider breaking them up

### For Interviewer Mode

1. **Question Preparation**: Review and customize initial question banks
2. **Response Time**: Give candidates adequate time to respond (configured at 120s timeout)
3. **Internet Connection**: Ensure stable connection for real-time processing
4. **Testing**: Test the bot with sample interviews before using in production
5. **Fallback**: Always have a human backup plan for critical interviews

### Security Considerations

1. **API Keys**: Never commit API keys to version control
2. **Data Storage**: Secure transcript storage (consider encryption)
3. **Access Control**: Limit access to meeting rooms and transcripts
4. **Compliance**: Ensure compliance with recording laws in your jurisdiction
5. **Data Retention**: Implement appropriate data retention policies

## Performance Optimization

### Reducing Latency

1. Use lower-latency Deepgram models: `model="nova-2"`
2. Optimize OpenAI calls with appropriate `max_tokens` limits
3. Use streaming where possible
4. Consider caching for repeated questions

### Cost Optimization

1. Use GPT-3.5 instead of GPT-4 for non-critical interviews
2. Implement question caching to reduce API calls
3. Monitor and set appropriate rate limits
4. Use Deepgram batch processing for non-real-time use cases

## Extending the Bot

### Adding New Interview Types

```python
# In src/interviewer.py
def _get_initial_questions(self) -> List[str]:
    questions = {
        # ... existing types ...
        "leadership": [
            "Describe your leadership style.",
            "How do you handle team conflicts?",
            # Add more questions...
        ]
    }
    return questions.get(self.interview_type, questions["general"])
```

### Adding TTS (Text-to-Speech)

```python
# In src/meeting_client.py
async def speak(self, text: str):
    """Convert text to speech using ElevenLabs or similar"""
    # Integrate with TTS service
    audio_data = await tts_service.synthesize(text)
    await self.send_audio(audio_data)
```

### Adding Video Recording

```python
# Add to src/meeting_client.py
async def start_recording(self):
    """Start recording the meeting"""
    if self.client:
        await self.client.start_recording()
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - feel free to use this project for commercial or personal purposes.

## Acknowledgments

- **Daily.co** for meeting infrastructure
- **Deepgram** for transcription services
- **OpenAI** for AI capabilities
- All contributors and users of this project

## Support

For support, please:
- Open an issue on GitHub
- Check existing documentation
- Review troubleshooting section

---

**Built with ❤️ for better interviewing**
