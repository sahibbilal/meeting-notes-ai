# Quick Start Guide

## Prerequisites

Before running the app, make sure you have:

1. ✅ **Node.js 18+** - [Download](https://nodejs.org/)
2. ✅ **Python 3.10+** - [Download](https://python.org/)
3. ✅ **Ollama** - [Download](https://ollama.ai/)

**Note:** ffmpeg is NOT required - faster-whisper includes it.

## Installation

### Windows

```powershell
# Run the setup script
.\setup.ps1
```

### Manual Setup

```bash
# 1. Install Node dependencies
npm install

# 2. Setup Python virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (macOS/Linux)
source venv/bin/activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Create data directories
mkdir -p data/recordings data/meetings data/exports

# 5. Copy environment file
cp .env.example .env
```

## Ollama Setup

```bash
# Start Ollama service
ollama serve

# Pull a model (in another terminal)
ollama pull llama3

# Or use a smaller model for faster performance
ollama pull mistral
```

## Running the App

```bash
# Development mode (hot reload)
npm run dev
```

The app will open automatically. If not, check the terminal for the URL (usually `http://localhost:5173`).

## Usage

### Recording a Meeting

1. Enter a meeting title (optional)
2. Click "Start Recording"
3. Speak or play meeting audio
4. Watch the live transcript appear
5. Click "Stop Recording" when done
6. Wait for AI to generate notes

### Viewing Past Meetings

1. Click "Past Meetings" tab
2. Click "View" on any meeting
3. See detailed notes, key points, decisions, and action items
4. Export as Markdown or PDF

## Troubleshooting

### Python module not found

Make sure you activated the virtual environment:

```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Ollama connection error

1. Make sure Ollama is running: `ollama serve`
2. Check if a model is installed: `ollama list`
3. Pull a model if needed: `ollama pull llama3`

### Audio not capturing

1. Check microphone permissions in system settings
2. Make sure no other app is using the microphone
3. Try selecting a different audio device

### Whisper model download

The first time you run transcription, Whisper will download the model (~150MB for base model). This is normal and only happens once.

## Configuration

Edit `.env` file to customize:

- `OLLAMA_MODEL` - Change AI model (llama3, mistral, etc.)
- `WHISPER_MODEL_SIZE` - Change transcription model size
  - `tiny` - Fastest, less accurate
  - `base` - Balanced (default)
  - `small` - Better accuracy
  - `medium` - High accuracy, slower
  - `large` - Best accuracy, very slow

## Building for Production

```bash
# Build the app
npm run build
npm run build:electron

# Output will be in dist-electron/
```

## Support

For issues or questions:
1. Check the logs in `meeting-notes.log`
2. Review the [README.md](README.md)
3. Check system requirements and dependencies
