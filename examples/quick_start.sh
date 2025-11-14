#!/bin/bash
# Quick start script for Interview Bot

echo "========================================"
echo "Interview Bot - Quick Start Setup"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env file and add your API keys:"
    echo "   - DAILY_API_KEY"
    echo "   - DAILY_ROOM_URL"
    echo "   - DEEPGRAM_API_KEY"
    echo "   - OPENAI_API_KEY (for interviewer mode)"
    echo ""
    echo "After adding your keys, run:"
    echo "   python main.py"
else
    echo "✅ .env file already exists"
    echo ""
    echo "To start the bot:"
    echo "   python main.py"
fi

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Quick Commands:"
echo "  Transcriber mode:  python main.py --mode transcriber"
echo "  Interviewer mode:  python main.py --mode interviewer"
echo "  Help:             python main.py --help"
echo ""
